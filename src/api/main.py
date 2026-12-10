"""Main FastAPI application entry point and factory."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator, Dict

from fastapi import FastAPI

from src.api.routes import api_v1_router
from src.api.schemas import ErrorResponse
from src.core.config import Settings, get_settings
from src.core.exceptions import register_exception_handlers
from src.core.middleware import register_middleware
from src.services.registry import get_service_registry
from src.utils.logging import configure_logging
from src.database.session import db_manager

OPENAPI_TAGS = [
    {
        "name": "System",
        "description": "API version discovery and metadata endpoints.",
    },
    {
        "name": "Health",
        "description": "Service liveness and subsystem readiness probes.",
    },
    {
        "name": "Disease Detection",
        "description": "Crop leaf disease detection and bilingual advisory.",
    },
    {
        "name": "Yield Prediction",
        "description": "Agronomic crop yield estimation endpoints.",
    },
    {
        "name": "Fertilizer Advice",
        "description": "NPK deficit analysis and fertilizer dosage recommendations.",
    },
    {
        "name": "Irrigation Guidance",
        "description": "Soil-moisture and weather-aware irrigation status.",
    },
    {
        "name": "Market Intelligence",
        "description": "Mandi price lookup and summary analytics.",
    },
    {
        "name": "Buyer Recommendations",
        "description": "Buyer procurement profiles and crop/quantity/location matching.",
    },
    {
        "name": "Group Selling",
        "description": "Farmer produce groups, quantity aggregation, buyer matching, and coordination.",
    },
    {
        "name": "Value Addition",
        "description": "Crop processing options, cost-benefit analysis, and market price based ranking.",
    },
    {
        "name": "Profit Estimation",
        "description": "Farm revenue, cost, ROI, and break-even analysis.",
    },
    {
        "name": "Weather",
        "description": "Location-based current weather and five-day forecasts.",
    },
]


def _configure_logging(log_level: str) -> None:
    """Configure JSON console logging and optional rotating file output."""
    import os
    configure_logging(log_level, os.getenv("KRISHISATHI_LOG_FILE"))
    # httpx logs full request URLs at INFO; OpenWeatherMap puts API keys in query strings.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Manage startup and shutdown lifecycle hooks."""
    logger = logging.getLogger("krishisathi.api")
    logger.info("Starting KrishiSathi Backend API")
    yield
    await get_service_registry().close()
    await db_manager.dispose()
    logger.info("Shutting down KrishiSathi Backend API")


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure a FastAPI application instance."""
    cfg = settings or get_settings()
    _configure_logging(cfg.log_level)

    application = FastAPI(
        title=cfg.app_name,
        description=cfg.app_description,
        version=cfg.app_version,
        docs_url=cfg.docs_url,
        redoc_url=cfg.redoc_url,
        openapi_url=cfg.openapi_url,
        openapi_tags=OPENAPI_TAGS,
        lifespan=lifespan,
        responses={
            400: {"model": ErrorResponse, "description": "Bad Request"},
            404: {"model": ErrorResponse, "description": "Not Found"},
            422: {"model": ErrorResponse, "description": "Validation Error"},
            500: {"model": ErrorResponse, "description": "Internal Server Error"},
        },
    )

    register_middleware(application, cfg)
    register_exception_handlers(application)

    @application.get("/", tags=["System"], summary="API root")
    async def root() -> Dict[str, str]:
        """Return basic service links for API consumers."""
        return {
            "service": cfg.app_name,
            "version": cfg.app_version,
            "api_v1": cfg.api_v1_prefix,
            "docs": cfg.docs_url,
            "redoc": cfg.redoc_url,
        }

    application.include_router(api_v1_router, prefix=cfg.api_v1_prefix)
    return application
app = create_app()
