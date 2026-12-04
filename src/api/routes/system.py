"""API v1 discovery and metadata endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from src.api.dependencies import get_app_settings
from src.api.schemas import APIResponse, VersionInfo
from src.core.config import Settings

router = APIRouter(tags=["System"])


@router.get(
    "/",
    response_model=APIResponse[VersionInfo],
    summary="API v1 metadata",
    description="Return API v1 versioning information, documentation URLs, and registered route prefixes.",
)
async def api_v1_info(
    request: Request,
    settings: Settings = Depends(get_app_settings),
) -> APIResponse[VersionInfo]:
    """Return version metadata and active route paths."""
    schema_paths = request.app.openapi().get("paths", {})
    routes = sorted(
        path for path in schema_paths if path.startswith(settings.api_v1_prefix)
    )
    payload = VersionInfo(
        api_version="v1",
        prefix=settings.api_v1_prefix,
        app_version=settings.app_version,
        docs_url=settings.docs_url,
        redoc_url=settings.redoc_url,
        available_routes=routes,
    )
    return APIResponse(message="KrishiSathi API v1 is active.", data=payload)
