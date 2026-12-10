"""Versioned API router aggregation.

Only service metadata, health probes and the register/login routes are public.
Every feature router is mounted behind ``require_authenticated_user``, so a valid
JWT is mandatory for disease detection, market data, planning tools, weather,
buyers, groups and value addition.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from src.api.routes.disease import router as disease_router
from src.api.routes.fertilizer import router as fertilizer_router
from src.api.routes.health import router as health_router
from src.api.routes.irrigation import router as irrigation_router
from src.api.routes.market import router as market_router
from src.api.routes.profit import router as profit_router
from src.api.routes.system import router as system_router
from src.api.routes.weather import router as weather_router
from src.api.routes.yield_pred import router as yield_router
from src.auth.dependencies import require_authenticated_user
from src.auth.router import router as auth_router
from src.modules.buyer_recommendation.router import router as buyer_recommendation_router
from src.modules.group_selling.router import router as group_selling_router
from src.modules.market_intelligence.router import router as market_intelligence_router
from src.modules.value_addition.router import router as value_addition_router

PUBLIC_ROUTERS = (system_router, health_router, auth_router)

PROTECTED_ROUTERS = (
    disease_router,
    yield_router,
    fertilizer_router,
    irrigation_router,
    market_intelligence_router,
    market_router,
    profit_router,
    buyer_recommendation_router,
    group_selling_router,
    value_addition_router,
    weather_router,
)

api_v1_router = APIRouter()
for _router in PUBLIC_ROUTERS:
    api_v1_router.include_router(_router)
for _router in PROTECTED_ROUTERS:
    api_v1_router.include_router(_router, dependencies=[Depends(require_authenticated_user)])

__all__ = ["api_v1_router", "PROTECTED_ROUTERS", "PUBLIC_ROUTERS"]
