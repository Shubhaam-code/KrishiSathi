"""HTTP endpoints for market price intelligence."""

from __future__ import annotations

import logging
from datetime import date

import httpx
from fastapi import APIRouter, HTTPException, Query

from src.modules.market_intelligence.schemas import MarketPriceAnalysis, MarketPriceCreate, MarketPriceRecord
from src.modules.market_intelligence.service import AgmarknetUnavailable, market_intelligence_service
from src.modules.market_intelligence.schemas import MarketPriceSearchRequest, MarketPriceSearchResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/market", tags=["Market Intelligence"])


@router.post("/prices", response_model=MarketPriceRecord, status_code=201,
             summary="Store a mandi price observation")
def add_price(payload: MarketPriceCreate) -> MarketPriceRecord:
    return market_intelligence_service.add_price(payload)


@router.get("/prices/analyze", response_model=MarketPriceAnalysis,
            summary="Compare mandi prices and inspect historical trends")
def analyze_prices(
    crop: str = Query(min_length=1), district: str | None = None, state: str | None = None,
    from_date: date | None = None, to_date: date | None = None,
) -> MarketPriceAnalysis:
    try:
        return market_intelligence_service.analyze_prices(crop, district, state, from_date, to_date)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/prices/search", response_model=MarketPriceSearchResponse,
             summary="Search prices with automatic AGMARKNET refresh and cache")
async def search_prices(payload: MarketPriceSearchRequest) -> MarketPriceSearchResponse:
    try:
        return await market_intelligence_service.search_prices(payload)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/prices/import/agmarknet", summary="Import mandi price observations from AGMARKNET")
async def import_agmarknet(
    crop: str = Query(min_length=1), state: str = Query(min_length=1),
    district: str | None = None, observation_date: date | None = Query(default=None, alias="date"),
    limit: int = Query(default=500, ge=1, le=500),
) -> dict:
    try:
        return await market_intelligence_service.import_agmarknet(
            crop, state, district, observation_date, limit
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except AgmarknetUnavailable as exc:
        logger.exception("AGMARKNET request failed")
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except httpx.HTTPError as exc:
        logger.exception("AGMARKNET request failed")
        raise HTTPException(status_code=503, detail="AGMARKNET data request failed") from exc
