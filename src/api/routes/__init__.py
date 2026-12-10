"""Versioned API router aggregation."""

from __future__ import annotations

from fastapi import APIRouter

from src.api.routes.disease import router as disease_router
from src.api.routes.fertilizer import router as fertilizer_router
from src.api.routes.health import router as health_router
from src.api.routes.irrigation import router as irrigation_router
from src.api.routes.market import router as market_router
from src.api.routes.profit import router as profit_router
from src.api.routes.system import router as system_router
from src.api.routes.yield_pred import router as yield_router
from src.auth.router import router as auth_router
from src.modules.buyer_recommendation.router import router as buyer_recommendation_router
from src.modules.group_selling.router import router as group_selling_router
from src.modules.market_intelligence.router import router as market_intelligence_router
from src.modules.value_addition.router import router as value_addition_router
from src.api.routes.weather import router as weather_router

api_v1_router = APIRouter()
api_v1_router.include_router(system_router)
api_v1_router.include_router(health_router)
api_v1_router.include_router(auth_router)
api_v1_router.include_router(disease_router)
api_v1_router.include_router(yield_router)
api_v1_router.include_router(fertilizer_router)
api_v1_router.include_router(irrigation_router)
api_v1_router.include_router(market_intelligence_router)
api_v1_router.include_router(market_router)
api_v1_router.include_router(profit_router)
api_v1_router.include_router(buyer_recommendation_router)
api_v1_router.include_router(group_selling_router)
api_v1_router.include_router(value_addition_router)
api_v1_router.include_router(weather_router)

__all__ = ["api_v1_router"]
