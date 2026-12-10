"""Market price ingestion, AGMARKNET mapping, and trend analysis."""

from __future__ import annotations

import asyncio
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from statistics import mean
from typing import Any

import httpx

from src.core.config import get_settings
from src.modules.market_intelligence.repository import MarketPriceRepository
from src.modules.market_intelligence.schemas import (
    DailyPriceTrend, MandiComparison, MarketPriceAnalysis, MarketPriceCreate,
    MarketPriceRecord, MarketPriceSearchRequest, MarketPriceSearchResponse,
)

AGMARKNET_DEFAULT_BASE_URL = "https://api.agmarknet.gov.in/v1"
AGMARKNET_HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "User-Agent": "Mozilla/5.0",
    "Origin": "https://agmarknet.gov.in",
    "Referer": "https://agmarknet.gov.in/",
}
_filter_cache: tuple[str, datetime, dict[str, Any]] | None = None
_search_locks: dict[tuple[str, str, date], asyncio.Lock] = {}
INDIA_TIMEZONE = timezone(timedelta(hours=5, minutes=30))


class AgmarknetUnavailable(RuntimeError):
    """AGMARKNET failed or returned an unusable response."""


class MarketIntelligenceService:
    """Business logic for mandi prices and historical market analysis."""

    def __init__(self, repository: MarketPriceRepository | None = None) -> None:
        self.repository = repository or MarketPriceRepository()

    def add_price(self, price: MarketPriceCreate) -> MarketPriceRecord:
        return self.repository.create(price)

    def analyze_prices(
        self, crop: str, district: str | None = None, state: str | None = None,
        from_date: date | None = None, to_date: date | None = None,
    ) -> MarketPriceAnalysis:
        if from_date and to_date and from_date > to_date:
            raise ValueError("from_date must be on or before to_date")
        records = self.repository.list_prices(
            crop, district, state,
            from_date.isoformat() if from_date else None,
            to_date.isoformat() if to_date else None,
        )
        per_mandi: dict[str, list[MarketPriceRecord]] = defaultdict(list)
        per_day: dict[date, list[float]] = defaultdict(list)
        for record in records:
            per_mandi[record.mandi].append(record)
            per_day[record.date].append(record.modal_price)
        comparison = [
            MandiComparison(mandi=mandi, latest_date=prices[-1].date,
                            latest_modal_price=prices[-1].modal_price, unit=prices[-1].unit)
            for mandi, prices in sorted(per_mandi.items(), key=lambda item: item[0].casefold())
        ]
        trend = [
            DailyPriceTrend(date=day, average_modal_price=round(mean(prices), 2), observations=len(prices))
            for day, prices in sorted(per_day.items())
        ]
        return MarketPriceAnalysis(
            crop=crop, count=len(records), unit=records[0].unit if records else "INR/quintal",
            comparison=comparison, trend=trend, records=records,
        )

    async def import_agmarknet(
        self, crop: str, state: str, district: str | None = None,
        observation_date: date | None = None, limit: int = 500,
    ) -> dict[str, Any]:
        settings = get_settings()
        base_url = (settings.agmarknet_api_url or AGMARKNET_DEFAULT_BASE_URL).rstrip("/")
        observation_date = observation_date or datetime.now(INDIA_TIMEZONE).date()
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                filters = await self._get_agmarknet_filters(client, base_url)
                commodity_id = self._find_filter_id(filters.get("cmdt_data", []), "cmdt_name", crop)
                state_id = self._find_filter_id(filters.get("state_data", []), "state_name", state)
                if commodity_id is None:
                    raise ValueError(f"AGMARKNET commodity not found: {crop}")
                if state_id is None:
                    raise ValueError(f"AGMARKNET state not found: {state}")
                body = {
                    "dashboard": "market_details_sp",
                    "date": observation_date.isoformat(),
                    "commodity": [commodity_id],
                    "state": [state_id],
                    "limit": limit,
                    "page": 1,
                    "format": "json",
                }
                rows: list[dict[str, Any]] = []
                page = 1
                while page <= 50:
                    body["page"] = page
                    response = await client.post(
                        f"{base_url}/dashboard-data/", json=body, headers=AGMARKNET_HEADERS
                    )
                    response.raise_for_status()
                    try:
                        payload = response.json()
                    except (TypeError, ValueError) as exc:
                        raise AgmarknetUnavailable("AGMARKNET returned invalid JSON") from exc
                    page_rows = self._extract_agmarknet_price_rows(payload)
                    rows.extend(page_rows[: max(0, limit - len(rows))])
                    pagination = payload.get("pagination", {})
                    if pagination is None:
                        pagination = {}
                    if not isinstance(pagination, dict):
                        raise AgmarknetUnavailable("AGMARKNET returned invalid pagination data")
                    try:
                        total_pages = int(pagination.get("total_pages", page))
                    except (TypeError, ValueError) as exc:
                        raise AgmarknetUnavailable("AGMARKNET returned invalid pagination data") from exc
                    if len(rows) >= limit or page >= total_pages:
                        break
                    page += 1
        except AgmarknetUnavailable:
            raise
        except httpx.HTTPError as exc:
            raise AgmarknetUnavailable("AGMARKNET data request failed") from exc
        imported = []
        for row in rows:
            try:
                price = self._map_agmarknet_row(row, crop, state, district, observation_date)
            except (TypeError, ValueError):
                continue
            imported.append(price)
        imported_at = datetime.now(timezone.utc)
        stored = self.repository.save_import(crop, state, observation_date, imported, imported_at)
        return {
            "source": "AGMARKNET 2.0", "crop": crop, "state": state,
            "date": observation_date, "market_date": observation_date,
            "imported_at": imported_at, "received": len(rows), "imported": len(stored),
            "records": stored,
        }

    @staticmethod
    def _extract_agmarknet_price_rows(payload: Any) -> list[dict[str, Any]]:
        """Read the supported AGMARKNET price response shapes without inventing rows."""
        if not isinstance(payload, dict):
            raise AgmarknetUnavailable("AGMARKNET returned an invalid price response")
        if payload.get("status") is False:
            message = payload.get("message") or payload.get("error") or "request rejected"
            normalized_message = " ".join(str(message).casefold().strip(" .!\t\r\n").split())
            if normalized_message in {
                "no data available",
                "no data found",
                "no records available",
                "no records found",
                "no record found",
            }:
                return []
            raise AgmarknetUnavailable(f"AGMARKNET rejected the price request: {message}")

        data = payload.get("data")
        if isinstance(data, list):
            candidates: Any = data
        elif isinstance(data, dict):
            candidates = next(
                (data[key] for key in ("records", "rows", "results") if key in data),
                None,
            )
            # Some successful no-result responses omit `records` entirely.
            if candidates is None and not data:
                candidates = []
        elif data is None and payload.get("status") is True:
            candidates = []
        else:
            candidates = None

        if candidates is None:
            data_keys = sorted(data.keys()) if isinstance(data, dict) else []
            raise AgmarknetUnavailable(
                "AGMARKNET returned an unsupported price response "
                f"(data_type={type(data).__name__}, data_keys={data_keys})"
            )
        if not isinstance(candidates, list) or any(not isinstance(row, dict) for row in candidates):
            raise AgmarknetUnavailable("AGMARKNET returned invalid price records")
        return candidates

    @staticmethod
    async def _get_agmarknet_filters(client: httpx.AsyncClient, base_url: str) -> dict[str, Any]:
        global _filter_cache
        now = datetime.now().astimezone()
        if (
            _filter_cache
            and _filter_cache[0] == base_url
            and (now - _filter_cache[1]).total_seconds() < 3600
        ):
            return _filter_cache[2]
        response = await client.get(f"{base_url}/daily-price-arrival/filters", headers=AGMARKNET_HEADERS)
        response.raise_for_status()
        try:
            payload = response.json()
        except (TypeError, ValueError) as exc:
            raise AgmarknetUnavailable("AGMARKNET returned invalid filter JSON") from exc
        if (
            not isinstance(payload, dict)
            or not payload.get("status")
            or not isinstance(payload.get("data"), dict)
        ):
            raise AgmarknetUnavailable("AGMARKNET returned invalid filter metadata")
        _filter_cache = (base_url, now, payload["data"])
        return payload["data"]

    @staticmethod
    def _find_filter_id(rows: list[dict[str, Any]], name_key: str, name: str) -> int | None:
        normalized = name.strip().casefold()
        for row in rows:
            if str(row.get(name_key, "")).strip().casefold() == normalized:
                key = "cmdt_id" if name_key == "cmdt_name" else "state_id"
                return int(row[key])
        return None

    @staticmethod
    def _map_agmarknet_row(
        row: dict[str, Any], crop: str, state: str, district: str | None,
        observation_date: date,
    ) -> MarketPriceCreate:
        def first(*keys: str) -> Any:
            return next((row[key] for key in keys if row.get(key) not in (None, "")), None)

        if row.get("status") and row["status"] != "Reported Markets":
            raise ValueError("Market has not reported prices for this date")
        raw_modal = first("modal_price_wt", "modal_price", "modal_price_rs")
        if raw_modal in (None, "", "NR"):
            raise ValueError("No modal price reported")
        return MarketPriceCreate(
            crop=first("cmdt_name", "commodity", "crop") or crop,
            mandi=first("mkt_name", "market", "mandi", "market_name"),
            district=first("district_name", "district") or district or "Unknown",
            state=first("state_name", "state") or state, market_date=observation_date,
            min_price=float(first("min_price", "min_price_rs")) if first("min_price", "min_price_rs") else None,
            max_price=float(first("max_price", "max_price_rs")) if first("max_price", "max_price_rs") else None,
            modal_price=float(raw_modal),
            unit=first("unit_name_price", "unit") or "Rs./Quintal", source="AGMARKNET",
        )

    async def search_prices(
        self, request: MarketPriceSearchRequest
    ) -> MarketPriceSearchResponse:
        settings = get_settings()
        today = datetime.now(INDIA_TIMEZONE).date()
        lock_date = request.market_date or today
        lock_key = (request.crop.casefold(), request.state.casefold(), lock_date)
        lock = _search_locks.setdefault(lock_key, asyncio.Lock())
        async with lock:
            return await self._search_prices_locked(request, today)

    async def _search_prices_locked(
        self, request: MarketPriceSearchRequest, today: date
    ) -> MarketPriceSearchResponse:
        settings = get_settings()
        candidates = (
            [request.market_date]
            if request.market_date
            else [today - timedelta(days=offset) for offset in range(settings.market_data_lookback_days + 1)]
        )
        latest_saved_date = self.repository.latest_market_date(
            request.crop, request.state, request.district
        )
        latest_saved_records = (
            self.repository.list_prices(
                request.crop, request.district, request.state,
                latest_saved_date.isoformat(), latest_saved_date.isoformat(),
            )
            if latest_saved_date
            else []
        )
        latest_saved_imported_at = max(
            (record.imported_at for record in latest_saved_records), default=None
        )

        for candidate in candidates:
            if candidate is None:
                continue
            run = self.repository.get_import_run(request.crop, request.state, candidate)
            if run and run["last_success_at"]:
                last_success = datetime.fromisoformat(run["last_success_at"])
                age = datetime.now(timezone.utc) - (
                    last_success.replace(tzinfo=timezone.utc) if last_success.tzinfo is None else last_success
                )
                if timedelta(0) <= age <= timedelta(minutes=settings.market_data_freshness_minutes):
                    records = self.repository.list_prices(
                        request.crop, request.district, request.state,
                        candidate.isoformat(), candidate.isoformat(),
                    )
                    if records:
                        return MarketPriceSearchResponse(
                            crop=request.crop, state=request.state, district=request.district,
                            market_date=candidate, imported_at=last_success,
                            status="cached", stale=False,
                            message="Returning recently imported AGMARKNET prices from cache.",
                            records=records,
                        )
                    if request.market_date:
                        return MarketPriceSearchResponse(
                            crop=request.crop, state=request.state, district=request.district,
                            market_date=candidate, imported_at=last_success,
                            status="no_data", stale=False,
                            message="AGMARKNET has no reported prices for this crop, location, and date.",
                            records=[],
                        )
                    continue

            try:
                await self.import_agmarknet(
                    request.crop, request.state, request.district, candidate
                )
            except ValueError:
                raise
            except (AgmarknetUnavailable, httpx.HTTPError) as exc:
                attempted_at = datetime.now(timezone.utc)
                self.repository.record_import_failure(
                    request.crop, request.state, candidate, attempted_at, str(exc)
                )
                stale_date = request.market_date or latest_saved_date
                stale_records = (
                    self.repository.list_prices(
                        request.crop, request.district, request.state,
                        stale_date.isoformat(), stale_date.isoformat(),
                    )
                    if stale_date
                    else []
                )
                stale_imported_at = max(
                    (record.imported_at for record in stale_records), default=None
                )
                return MarketPriceSearchResponse(
                    crop=request.crop, state=request.state, district=request.district,
                    market_date=stale_date, imported_at=stale_imported_at,
                    status="stale", stale=True,
                    message=(
                        "AGMARKNET could not be refreshed. Showing previously saved prices as stale."
                        if stale_records
                        else "AGMARKNET could not be reached and no saved prices are available."
                    ),
                    records=stale_records,
                )

            run = self.repository.get_import_run(request.crop, request.state, candidate)
            imported_at = (
                datetime.fromisoformat(run["last_success_at"])
                if run and run["last_success_at"]
                else datetime.now(timezone.utc)
            )
            records = self.repository.list_prices(
                request.crop, request.district, request.state,
                candidate.isoformat(), candidate.isoformat(),
            )
            if records:
                return MarketPriceSearchResponse(
                    crop=request.crop, state=request.state, district=request.district,
                    market_date=candidate, imported_at=imported_at,
                    status="fresh", stale=False,
                    message="Fetched current reported prices from AGMARKNET.",
                    records=records,
                )
            if request.market_date:
                return MarketPriceSearchResponse(
                    crop=request.crop, state=request.state, district=request.district,
                    market_date=candidate, imported_at=imported_at,
                    status="no_data", stale=False,
                    message="AGMARKNET has no reported prices for this crop, location, and date.",
                    records=[],
                )

        if latest_saved_records:
            return MarketPriceSearchResponse(
                crop=request.crop, state=request.state, district=request.district,
                market_date=latest_saved_date, imported_at=latest_saved_imported_at,
                status="stale", stale=True,
                message="No recent AGMARKNET price was reported. Showing the latest saved prices as stale.",
                records=latest_saved_records,
            )
        return MarketPriceSearchResponse(
            crop=request.crop, state=request.state, district=request.district,
            market_date=None, imported_at=None, status="no_data", stale=False,
            message="No AGMARKNET prices were reported for this crop and location in the recent date range.",
            records=[],
        )


market_intelligence_service = MarketIntelligenceService()
