"""Health check and readiness endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from src.api.dependencies import get_app_settings
from src.api.schemas import APIResponse, HealthStatus, ReadinessStatus
from src.core.config import Settings
from src.database.session import db_manager
from src.services.registry import get_service_registry

router = APIRouter(prefix="/health", tags=["Health"])


@router.get(
    "",
    response_model=APIResponse[HealthStatus],
    summary="Service liveness check",
    description="Verify that the KrishiSathi FastAPI backend is running and responsive.",
)
async def health_check(
    settings: Settings = Depends(get_app_settings),
) -> APIResponse[HealthStatus]:
    """Return service liveness metadata."""
    payload = HealthStatus(
        status="ok",
        service=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
    )
    return APIResponse(message="Service is healthy.", data=payload)


@router.get(
    "/ready",
    response_model=APIResponse[ReadinessStatus],
    summary="Subsystem readiness check",
    description="Report readiness status for core backend subsystems.",
)
async def readiness_check() -> APIResponse[ReadinessStatus]:
    """Report readiness of configured backend subsystems."""
    db_ok = await db_manager.check_connection()
    cache_backend = await get_service_registry().cache.ping()
    payload = ReadinessStatus(
        status="ready" if db_ok else "degraded",
        api_version="v1",
        checks={
            "api_router": "ready",
            "error_handlers": "ready",
            "database": "connected" if db_ok else "unavailable",
            "cache": cache_backend,
            "service_registry": "ready",
        },
    )
    return APIResponse(message="Readiness checks completed.", data=payload)
