"""Tests for Amrit's market price intelligence module."""

from __future__ import annotations

import asyncio
import sqlite3
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from src.api.main import app
from src.modules.market_intelligence.repository import MarketPriceRepository
from src.modules.market_intelligence.schemas import MarketPriceCreate, MarketPriceSearchRequest
from src.modules.market_intelligence.service import AgmarknetUnavailable, MarketIntelligenceService


def make_price(mandi: str, day: str, modal: float) -> MarketPriceCreate:
    return MarketPriceCreate(
        crop="tomato", mandi=mandi, district="Bhopal", state="Madhya Pradesh",
        date=date.fromisoformat(day), min_price=modal - 100, max_price=modal + 100,
        modal_price=modal,
    )


def test_market_price_validation_rejects_inconsistent_prices() -> None:
    with pytest.raises(ValueError, match="modal_price"):
        MarketPriceCreate(
            crop="tomato", mandi="Bhopal", district="Bhopal", state="Madhya Pradesh",
            date=date(2026, 12, 1), min_price=900, max_price=1100, modal_price=1200,
        )


def test_repository_persists_and_filters_market_prices(tmp_path) -> None:
    repository = MarketPriceRepository(str(tmp_path / "market.sqlite3"))
    repository.create(make_price("Bhopal", "2026-12-01", 1000))
    repository.create(make_price("Indore", "2026-12-02", 1200))

    rows = repository.list_prices("TOMATO", state="Madhya Pradesh")

    assert len(rows) == 2
    assert rows[0].mandi == "Bhopal"
    assert rows[1].modal_price == 1200
    assert repository.list_prices("tomato", district="Indore") == []


def test_repository_migrates_old_schema_and_updates_retried_import(tmp_path) -> None:
    database_path = tmp_path / "legacy-market.sqlite3"
    with sqlite3.connect(database_path) as legacy_db:
        legacy_db.execute(
            """CREATE TABLE market_prices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                crop TEXT NOT NULL COLLATE NOCASE,
                mandi TEXT NOT NULL,
                district TEXT NOT NULL COLLATE NOCASE,
                state TEXT NOT NULL COLLATE NOCASE,
                observation_date TEXT NOT NULL,
                min_price REAL NOT NULL CHECK(min_price >= 0),
                max_price REAL NOT NULL CHECK(max_price >= 0),
                modal_price REAL NOT NULL CHECK(modal_price >= 0),
                unit TEXT NOT NULL,
                source TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                CHECK(min_price <= max_price),
                CHECK(modal_price >= min_price AND modal_price <= max_price)
            )"""
        )
        legacy_db.execute(
            """INSERT INTO market_prices
            (crop,mandi,district,state,observation_date,min_price,max_price,modal_price,unit,source)
            VALUES ('tomato','Bhopal','Bhopal','Madhya Pradesh','2026-12-04',900,1100,1000,
                    'Rs./Quintal','AGMARKNET')"""
        )
        legacy_db.execute(
            "CREATE INDEX idx_market_prices_crop_date ON market_prices(crop, observation_date)"
        )

    repository = MarketPriceRepository(str(database_path))
    updated = repository.create(
        MarketPriceCreate(
            crop="tomato", mandi="Bhopal", district="Bhopal", state="Madhya Pradesh",
            date=date(2026, 12, 4), min_price=None, max_price=None, modal_price=1050,
            unit="Rs./Quintal", source="AGMARKNET",
        )
    )

    rows = repository.list_prices("tomato")
    assert updated.id == rows[0].id
    assert len(rows) == 1
    assert rows[0].modal_price == 1050
    assert rows[0].min_price is None
    assert rows[0].max_price is None
    assert rows[0].imported_at


def test_repeated_successful_import_updates_rows_without_duplicates(tmp_path) -> None:
    repository = MarketPriceRepository(str(tmp_path / "repeated-import.sqlite3"))
    market_day = date(2026, 12, 4)
    first_time = datetime(2026, 12, 4, 10, tzinfo=timezone.utc)
    second_time = datetime(2026, 12, 4, 11, tzinfo=timezone.utc)
    first_price = MarketPriceCreate(
        crop="tomato", mandi="Bhopal", district="Bhopal", state="Madhya Pradesh",
        market_date=market_day, min_price=None, max_price=None, modal_price=1000,
        unit="Rs./Quintal", source="AGMARKNET",
    )
    refreshed_price = first_price.model_copy(update={"modal_price": 1100})

    repository.save_import("tomato", "Madhya Pradesh", market_day, [first_price], first_time)
    repository.save_import("tomato", "Madhya Pradesh", market_day, [refreshed_price], second_time)

    records = repository.list_prices("tomato", state="Madhya Pradesh")
    run = repository.get_import_run("tomato", "Madhya Pradesh", market_day)
    assert len(records) == 1
    assert records[0].modal_price == 1100
    assert records[0].imported_at == second_time
    assert run["record_count"] == 1
    assert datetime.fromisoformat(run["last_success_at"]) == second_time


def test_service_builds_mandi_comparison_and_daily_trend(tmp_path) -> None:
    service = MarketIntelligenceService(MarketPriceRepository(str(tmp_path / "market.sqlite3")))
    service.add_price(make_price("Bhopal", "2026-12-01", 1000))
    service.add_price(make_price("Indore", "2026-12-01", 1200))
    service.add_price(make_price("Bhopal", "2026-12-02", 1100))

    analysis = service.analyze_prices("tomato")

    assert analysis.count == 3
    assert [(item.mandi, item.latest_modal_price) for item in analysis.comparison] == [
        ("Bhopal", 1100), ("Indore", 1200)
    ]
    assert analysis.trend[0].average_modal_price == 1100
    assert analysis.trend[0].observations == 2


def test_service_rejects_reversed_date_range(tmp_path) -> None:
    service = MarketIntelligenceService(MarketPriceRepository(str(tmp_path / "market.sqlite3")))

    with pytest.raises(ValueError, match="from_date"):
        service.analyze_prices("tomato", from_date=date(2026, 12, 2), to_date=date(2026, 12, 1))


def test_search_returns_fresh_cached_import_without_calling_agmarknet(tmp_path, monkeypatch) -> None:
    from src.modules.market_intelligence import service as market_service_module

    repository = MarketPriceRepository(str(tmp_path / "fresh-cache.sqlite3"))
    service = MarketIntelligenceService(repository)
    market_day = date(2026, 12, 4)
    imported_at = datetime.now(timezone.utc)
    price = MarketPriceCreate(
        crop="tomato", mandi="Bhopal", district="Bhopal", state="Madhya Pradesh",
        market_date=market_day, min_price=None, max_price=None, modal_price=1000,
        unit="Rs./Quintal", source="AGMARKNET",
    )
    repository.save_import("tomato", "Madhya Pradesh", market_day, [price], imported_at)
    monkeypatch.setattr(
        market_service_module,
        "get_settings",
        lambda: SimpleNamespace(market_data_freshness_minutes=360, market_data_lookback_days=7),
    )

    async def unexpected_import(*_args, **_kwargs):
        raise AssertionError("A fresh successful import must be served from cache")

    monkeypatch.setattr(service, "import_agmarknet", unexpected_import)
    result = asyncio.run(service.search_prices(MarketPriceSearchRequest(
        crop="tomato", state="Madhya Pradesh", district="Bhopal", market_date=market_day
    )))

    assert result.status == "cached"
    assert result.stale is False
    assert result.market_date == market_day
    assert result.imported_at == imported_at
    assert result.records[0].market_date == market_day
    assert result.records[0].date == market_day
    assert result.records[0].imported_at == imported_at


def test_search_refreshes_missing_data_and_persists_fetched_timestamp(tmp_path, monkeypatch) -> None:
    from src.modules.market_intelligence import service as market_service_module

    repository = MarketPriceRepository(str(tmp_path / "fresh-import.sqlite3"))
    service = MarketIntelligenceService(repository)
    market_day = date(2026, 12, 4)
    calls = []
    monkeypatch.setattr(
        market_service_module,
        "get_settings",
        lambda: SimpleNamespace(market_data_freshness_minutes=360, market_data_lookback_days=7),
    )

    async def fake_import(crop, state, district, observation_date):
        calls.append((crop, state, district, observation_date))
        price = MarketPriceCreate(
            crop=crop, mandi="Bhopal", district="Bhopal", state=state,
            market_date=observation_date, min_price=None, max_price=None, modal_price=1234,
            unit="Rs./Quintal", source="AGMARKNET",
        )
        repository.save_import(crop, state, observation_date, [price], datetime.now(timezone.utc))

    monkeypatch.setattr(service, "import_agmarknet", fake_import)
    result = asyncio.run(service.search_prices(MarketPriceSearchRequest(
        crop="tomato", state="Madhya Pradesh", district="Bhopal", market_date=market_day
    )))

    assert calls == [("tomato", "Madhya Pradesh", "Bhopal", market_day)]
    assert result.status == "fresh"
    assert result.stale is False
    assert result.records[0].modal_price == 1234
    assert result.records[0].imported_at == result.imported_at


def test_search_returns_old_records_as_stale_when_refresh_fails(tmp_path, monkeypatch) -> None:
    from src.modules.market_intelligence import service as market_service_module

    repository = MarketPriceRepository(str(tmp_path / "stale-fallback.sqlite3"))
    service = MarketIntelligenceService(repository)
    market_day = date(2026, 12, 3)
    old_imported_at = datetime.now(timezone.utc) - timedelta(hours=8)
    price = MarketPriceCreate(
        crop="tomato", mandi="Bhopal", district="Bhopal", state="Madhya Pradesh",
        market_date=market_day, min_price=None, max_price=None, modal_price=900,
        unit="Rs./Quintal", source="AGMARKNET",
    )
    repository.save_import("tomato", "Madhya Pradesh", market_day, [price], old_imported_at)
    monkeypatch.setattr(
        market_service_module,
        "get_settings",
        lambda: SimpleNamespace(market_data_freshness_minutes=60, market_data_lookback_days=7),
    )

    async def failed_import(*_args, **_kwargs):
        raise AgmarknetUnavailable("upstream unavailable")

    monkeypatch.setattr(service, "import_agmarknet", failed_import)
    result = asyncio.run(service.search_prices(MarketPriceSearchRequest(
        crop="tomato", state="Madhya Pradesh", district="Bhopal", market_date=market_day
    )))

    run = repository.get_import_run("tomato", "Madhya Pradesh", market_day)
    assert result.status == "stale"
    assert result.stale is True
    assert result.market_date == market_day
    assert result.imported_at == old_imported_at
    assert result.records[0].modal_price == 900
    assert datetime.fromisoformat(run["last_success_at"]) == old_imported_at
    assert run["last_error"] == "upstream unavailable"


def test_search_finds_latest_available_market_date(tmp_path, monkeypatch) -> None:
    from src.modules.market_intelligence import service as market_service_module

    repository = MarketPriceRepository(str(tmp_path / "latest-date.sqlite3"))
    service = MarketIntelligenceService(repository)
    today = datetime.now(timezone(timedelta(hours=5, minutes=30))).date()
    yesterday = today - timedelta(days=1)
    requested_dates = []
    monkeypatch.setattr(
        market_service_module,
        "get_settings",
        lambda: SimpleNamespace(market_data_freshness_minutes=360, market_data_lookback_days=1),
    )

    async def fake_import(crop, state, district, observation_date):
        requested_dates.append(observation_date)
        prices = []
        if observation_date == yesterday:
            prices = [MarketPriceCreate(
                crop=crop, mandi="Bhopal", district="Bhopal", state=state,
                market_date=observation_date, min_price=None, max_price=None, modal_price=1500,
                unit="Rs./Quintal", source="AGMARKNET",
            )]
        repository.save_import(crop, state, observation_date, prices, datetime.now(timezone.utc))

    monkeypatch.setattr(service, "import_agmarknet", fake_import)
    result = asyncio.run(service.search_prices(MarketPriceSearchRequest(
        crop="tomato", state="Madhya Pradesh", district="Bhopal"
    )))

    assert requested_dates == [today, yesterday]
    assert result.status == "fresh"
    assert result.market_date == yesterday
    assert result.records[0].modal_price == 1500


def test_concurrent_searches_share_one_import(tmp_path, monkeypatch) -> None:
    from src.modules.market_intelligence import service as market_service_module

    repository = MarketPriceRepository(str(tmp_path / "concurrent-search.sqlite3"))
    service = MarketIntelligenceService(repository)
    market_day = date(2026, 12, 4)
    calls = 0
    monkeypatch.setattr(
        market_service_module,
        "get_settings",
        lambda: SimpleNamespace(market_data_freshness_minutes=360, market_data_lookback_days=7),
    )

    async def fake_import(crop, state, district, observation_date):
        nonlocal calls
        calls += 1
        await asyncio.sleep(0.02)
        price = MarketPriceCreate(
            crop=crop, mandi="Bhopal", district="Bhopal", state=state,
            market_date=observation_date, min_price=None, max_price=None, modal_price=1250,
            unit="Rs./Quintal", source="AGMARKNET",
        )
        repository.save_import(crop, state, observation_date, [price], datetime.now(timezone.utc))

    monkeypatch.setattr(service, "import_agmarknet", fake_import)
    request = MarketPriceSearchRequest(
        crop="tomato", state="Madhya Pradesh", district="Bhopal", market_date=market_day
    )

    async def run_both():
        return await asyncio.gather(service.search_prices(request), service.search_prices(request))

    results = asyncio.run(run_both())

    assert calls == 1
    assert {result.status for result in results} == {"fresh", "cached"}


def test_agmarknet_record_mapping_accepts_common_date_formats() -> None:
    mapped = MarketIntelligenceService._map_agmarknet_row(
        {
            "status": "Reported Markets", "cmdt_name": "Tomato", "mkt_name": "Bhopal",
            "district_name": "Bhopal", "state_name": "Madhya Pradesh", "modal_price_wt": "2100",
        },
        "tomato", "Madhya Pradesh", None, date(2026, 12, 4),
    )

    assert mapped.date == date(2026, 12, 4)
    assert mapped.source == "AGMARKNET"
    assert mapped.modal_price == 2100


def test_agmarknet_price_parser_accepts_list_and_empty_success_responses() -> None:
    rows = [{"mkt_name": "Bhopal", "modal_price_wt": "2100"}]

    assert MarketIntelligenceService._extract_agmarknet_price_rows(
        {"status": True, "data": rows}
    ) == rows
    assert MarketIntelligenceService._extract_agmarknet_price_rows(
        {"status": True, "data": {"records": []}}
    ) == []
    assert MarketIntelligenceService._extract_agmarknet_price_rows(
        {"status": True, "data": None}
    ) == []
    assert MarketIntelligenceService._extract_agmarknet_price_rows(
        {"status": False, "message": "No data available."}
    ) == []


def test_agmarknet_price_parser_explains_unsupported_response_shape() -> None:
    with pytest.raises(AgmarknetUnavailable, match="unsupported price response"):
        MarketIntelligenceService._extract_agmarknet_price_rows(
            {"status": True, "data": {"unexpected": []}}
        )


def test_agmarknet_import_fetches_maps_and_persists_records(tmp_path, monkeypatch) -> None:
    from src.modules.market_intelligence import service as market_service_module

    filter_payload = {
        "status": True,
        "data": {
            "cmdt_data": [{"cmdt_id": 65, "cmdt_name": "Tomato"}],
            "state_data": [{"state_id": 19, "state_name": "Madhya Pradesh"}],
        },
    }
    price_payload = {
        "status": True,
        "data": {"records": [
            {"status": "Reported Markets", "cmdt_name": "Tomato", "mkt_name": "Bhopal",
             "district_name": "Bhopal", "state_name": "Madhya Pradesh",
             "modal_price_wt": "2100", "unit_name_price": "Rs./Quintal"},
            {"status": "Non-reported Markets", "mkt_name": "Another Mandi"},
        ]},
        "pagination": {"total_pages": 1},
    }

    class FakeResponse:
        def __init__(self, payload: dict) -> None:
            self.payload = payload

        def raise_for_status(self) -> None:
            pass

        def json(self) -> dict:
            return self.payload

    class FakeAsyncClient:
        def __init__(self, **_kwargs) -> None:
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args) -> None:
            pass

        async def get(self, url: str, headers: dict):
            assert url == "https://prices.example/api/daily-price-arrival/filters"
            return FakeResponse(filter_payload)

        async def post(self, url: str, json: dict, headers: dict):
            assert url == "https://prices.example/api/dashboard-data/"
            assert json["commodity"] == [65]
            assert json["state"] == [19]
            return FakeResponse(price_payload)

    monkeypatch.setattr(
        market_service_module,
        "get_settings",
        lambda: SimpleNamespace(agmarknet_api_url="https://prices.example/api"),
    )
    monkeypatch.setattr(market_service_module, "_filter_cache", None)
    monkeypatch.setattr(market_service_module.httpx, "AsyncClient", FakeAsyncClient)
    service = MarketIntelligenceService(MarketPriceRepository(str(tmp_path / "import.sqlite3")))

    result = asyncio.run(
        service.import_agmarknet("tomato", state="Madhya Pradesh", observation_date=date(2026, 12, 4))
    )

    assert result["received"] == 2
    assert result["imported"] == 1
    assert result["records"][0].source == "AGMARKNET"
    assert result["records"][0].min_price is None
    assert service.analyze_prices("tomato").count == 1


def test_market_api_stores_and_returns_price_analysis(tmp_path, monkeypatch) -> None:
    from src.modules.market_intelligence import router as market_router_module

    monkeypatch.setattr(
        market_router_module,
        "market_intelligence_service",
        MarketIntelligenceService(MarketPriceRepository(str(tmp_path / "api-market.sqlite3"))),
    )
    client = TestClient(app)
    response = client.post(
        "/api/v1/market/prices",
        json={
            "crop": "tomato", "mandi": "Bhopal", "district": "Bhopal",
            "state": "Madhya Pradesh", "date": "2026-12-04",
            "min_price": 1800, "max_price": 2400, "modal_price": 2100,
        },
    )

    assert response.status_code == 201
    assert response.json()["id"] > 0
    analysis = client.get("/api/v1/market/prices/analyze", params={"crop": "tomato"})
    assert analysis.status_code == 200
    assert analysis.json()["count"] == 1
    assert analysis.json()["comparison"][0]["latest_modal_price"] == 2100
    assert analysis.json()["records"][0]["date"] == "2026-12-04"
    assert analysis.json()["records"][0]["market_date"] == "2026-12-04"
    assert analysis.json()["records"][0]["imported_at"]


def test_market_search_endpoint_returns_freshness_fields(tmp_path, monkeypatch) -> None:
    from src.modules.market_intelligence import router as market_router_module

    repository = MarketPriceRepository(str(tmp_path / "search-api.sqlite3"))
    service = MarketIntelligenceService(repository)
    market_day = date(2026, 12, 4)
    imported_at = datetime.now(timezone.utc)
    price = MarketPriceCreate(
        crop="tomato", mandi="Bhopal", district="Bhopal", state="Madhya Pradesh",
        market_date=market_day, min_price=None, max_price=None, modal_price=1450,
        unit="Rs./Quintal", source="AGMARKNET",
    )
    repository.save_import("tomato", "Madhya Pradesh", market_day, [price], imported_at)
    monkeypatch.setattr(market_router_module, "market_intelligence_service", service)

    response = TestClient(app).post(
        "/api/v1/market/prices/search",
        json={
            "crop": "tomato", "state": "Madhya Pradesh", "district": "Bhopal",
            "market_date": "2026-12-04",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "cached"
    assert body["stale"] is False
    assert body["market_date"] == "2026-12-04"
    assert body["imported_at"]
    assert body["records"][0]["modal_price"] == 1450


def test_market_api_rejects_invalid_price_range(tmp_path, monkeypatch) -> None:
    from src.modules.market_intelligence import router as market_router_module

    monkeypatch.setattr(
        market_router_module,
        "market_intelligence_service",
        MarketIntelligenceService(MarketPriceRepository(str(tmp_path / "invalid-market.sqlite3"))),
    )
    response = TestClient(app).post(
        "/api/v1/market/prices",
        json={
            "crop": "tomato", "mandi": "Bhopal", "district": "Bhopal",
            "state": "Madhya Pradesh", "date": "2026-12-04",
            "min_price": 2300, "max_price": 1800, "modal_price": 2100,
        },
    )

    assert response.status_code == 422
