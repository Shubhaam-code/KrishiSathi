"""Domain service classes integrating ML, agronomy, market intelligence, and caching."""

from __future__ import annotations

import hashlib
from typing import Any, Callable, Dict, Optional

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.routes.disease import run_ml_disease_inference
from src.api.routes.fertilizer import FertilizerRecommendRequest, recommend_fertilizer
from src.api.routes.profit import ProfitEstimateRequest, estimate_profit
from src.api.routes.yield_pred import YieldPredictRequest, predict_yield
from src.models import MarketPrice
from src.models.schemas import MarketPriceRead
from src.services.cache import CacheService, build_cache_key


class DiseaseService:
    """Coordinates crop leaf disease inference with SHA-256 image result caching."""

    def __init__(
        self,
        cache: CacheService,
        detector: Callable[[bytes, int, bool, str], Dict[str, Any]] = run_ml_disease_inference,
    ) -> None:
        self._cache = cache
        self._detector = detector

    async def detect(
        self,
        raw_bytes: bytes,
        top_k: int = 3,
        include_gradcam: bool = False,
        language: str = "en",
    ) -> Dict[str, Any]:
        """Run or retrieve cached disease prediction for the uploaded leaf bytes."""
        digest = hashlib.sha256(raw_bytes).hexdigest()
        cache_key = build_cache_key(
            "disease",
            {"sha256": digest, "top_k": top_k, "gradcam": include_gradcam, "language": language},
        )
        cached = await self._cache.get_json(cache_key)
        if cached is not None:
            return cached

        result = self._detector(raw_bytes, top_k, include_gradcam, language)
        await self._cache.set_json(cache_key, result)
        return result


class AdvisoryService:
    """Integrates agronomic yield, fertilizer, and profit calculation workflows."""

    async def forecast_yield(self, payload: YieldPredictRequest) -> Dict[str, Any]:
        """Generate yield forecast payload."""
        response = await predict_yield(payload)
        return response.data.model_dump()

    async def recommend_fertilizers(self, payload: FertilizerRecommendRequest) -> Dict[str, Any]:
        """Generate NPK fertilizer guidance payload."""
        response = await recommend_fertilizer(payload)
        return response.data.model_dump()

    async def estimate_crop_profit(self, payload: ProfitEstimateRequest) -> Dict[str, Any]:
        """Generate profit & break-even analysis payload."""
        response = await estimate_profit(payload)
        return response.data.model_dump()


class MarketService:
    """Database-backed mandi price service with query-level caching."""

    def __init__(self, cache: CacheService) -> None:
        self._cache = cache

    async def get_prices(
        self,
        session: AsyncSession,
        crop_name: Optional[str] = None,
        state: Optional[str] = None,
        district: Optional[str] = None,
        limit: int = 20,
    ) -> Dict[str, Any]:
        """Fetch mandi prices from cache or PostgreSQL/SQLite."""
        cache_key = build_cache_key(
            "market_prices",
            {
                "crop_name": crop_name,
                "state": state,
                "district": district,
                "limit": limit,
            },
        )
        cached = await self._cache.get_json(cache_key)
        if cached is not None:
            return cached

        stmt = select(MarketPrice)
        if crop_name:
            stmt = stmt.where(MarketPrice.crop_name.ilike(f"%{crop_name.strip()}%"))
        if state:
            stmt = stmt.where(MarketPrice.state.ilike(f"%{state.strip()}%"))
        if district:
            stmt = stmt.where(MarketPrice.district.ilike(f"%{district.strip()}%"))

        stmt = stmt.order_by(desc(MarketPrice.price_date), desc(MarketPrice.id)).limit(limit)
        rows = (await session.scalars(stmt)).all()
        items = [MarketPriceRead.model_validate(row).model_dump(mode="json") for row in rows]

        if items:
            modals = [item["modal_price_per_quintal"] for item in items]
            avg_modal: Optional[float] = round(sum(modals) / len(modals), 2)
            high_modal: Optional[float] = max(modals)
            low_modal: Optional[float] = min(modals)
        else:
            avg_modal = high_modal = low_modal = None

        payload = {
            "count": len(items),
            "average_modal_price_per_quintal": avg_modal,
            "highest_modal_price_per_quintal": high_modal,
            "lowest_modal_price_per_quintal": low_modal,
            "prices": items,
        }
        await self._cache.set_json(cache_key, payload)
        return payload


class FarmOrchestratorService:
    """Coordinates cross-module data flow from yield -> market -> profit & fertilizer."""

    def __init__(self, advisory_service: AdvisoryService, market_service: MarketService) -> None:
        self._advisory = advisory_service
        self._market = market_service

    async def evaluate_farm_outlook(
        self,
        session: AsyncSession,
        crop_name: str,
        area_acres: float,
        state: Optional[str] = None,
        nitrogen_ppm: float = 100.0,
        phosphorus_ppm: float = 45.0,
        potassium_ppm: float = 150.0,
        total_input_cost_inr: float = 15000.0,
        fallback_price_per_quintal: float = 2200.0,
        language: str = "en",
    ) -> Dict[str, Any]:
        """Run an integrated pipeline combining yield, market pricing, profit, and fertilizer advice."""
        yield_result = await self._advisory.forecast_yield(
            YieldPredictRequest(
                crop_name=crop_name,
                area_acres=area_acres,
                nitrogen_ppm=nitrogen_ppm,
                phosphorus_ppm=phosphorus_ppm,
                potassium_ppm=potassium_ppm,
            )
        )
        market_result = await self._market.get_prices(
            session=session,
            crop_name=crop_name,
            state=state,
            limit=10,
        )
        effective_price = (
            market_result["average_modal_price_per_quintal"]
            if market_result["average_modal_price_per_quintal"] is not None
            else fallback_price_per_quintal
        )
        profit_result = await self._advisory.estimate_crop_profit(
            ProfitEstimateRequest(
                crop_name=crop_name,
                area_acres=area_acres,
                expected_yield_quintals_per_acre=yield_result["predicted_yield_quintals_per_acre"],
                market_price_per_quintal=effective_price,
                other_cost=total_input_cost_inr,
            )
        )
        fertilizer_result = await self._advisory.recommend_fertilizers(
            FertilizerRecommendRequest(
                crop_name=crop_name,
                area_acres=area_acres,
                nitrogen_ppm=nitrogen_ppm,
                phosphorus_ppm=phosphorus_ppm,
                potassium_ppm=potassium_ppm,
                language=language,
            )
        )

        return {
            "crop_name": crop_name,
            "area_acres": area_acres,
            "effective_market_price_per_quintal": effective_price,
            "yield_forecast": yield_result,
            "market_summary": market_result,
            "profit_estimate": profit_result,
            "fertilizer_plan": fertilizer_result,
        }
