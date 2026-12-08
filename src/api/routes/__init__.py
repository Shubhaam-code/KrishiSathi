"""Versioned API router aggregation."""

from __future__ import annotations

from fastapi import APIRouter

from src.modules.market_intelligence.router import router as market_intelligence_router
from src.api.routes.health import router as health_router
from src.api.routes.system import router as system_router

api_v1_router = APIRouter()
api_v1_router.include_router(system_router)
api_v1_router.include_router(health_router)
api_v1_router.include_router(market_intelligence_router)

__all__ = ["api_v1_router"]

from src.auth.router import router as auth_router
api_v1_router.include_router(auth_router)
