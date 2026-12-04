"""Reusable FastAPI dependency providers."""

from __future__ import annotations

from typing import Optional

from fastapi import Depends, Request

from src.core.config import Settings, get_settings


def get_app_settings() -> Settings:
    """Provide cached application settings."""
    return get_settings()


def get_request_id(request: Request) -> Optional[str]:
    """Retrieve the request correlation ID attached by middleware."""
    return getattr(request.state, "request_id", None)


def get_api_context(
    settings: Settings = Depends(get_app_settings),
    request_id: Optional[str] = Depends(get_request_id),
) -> dict[str, Optional[str]]:
    """Bundle common request context for route handlers."""
    return {
        "environment": settings.environment,
        "version": settings.app_version,
        "request_id": request_id,
    }
