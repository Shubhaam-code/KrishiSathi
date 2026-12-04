"""Shared Pydantic schemas for API responses, health checks, and errors."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Generic, List, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ErrorDetail(BaseModel):
    """Standard error payload returned inside ErrorResponse."""

    code: str = Field(..., examples=["NOT_FOUND"])
    message: str = Field(..., examples=["Resource not found."])
    request_id: Optional[str] = Field(default=None)
    details: Optional[Any] = Field(default=None)


class ErrorResponse(BaseModel):
    """Envelope returned for all handled error responses."""

    success: bool = Field(default=False)
    error: ErrorDetail


class APIResponse(BaseModel, Generic[T]):
    """Standard success envelope for versioned API responses."""

    success: bool = Field(default=True)
    message: str = Field(default="OK")
    data: T


class HealthStatus(BaseModel):
    """Liveness and service metadata returned by /api/v1/health."""

    status: str = Field(default="ok")
    service: str
    version: str
    environment: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ReadinessStatus(BaseModel):
    """Readiness status of backend subsystems and planned module routers."""

    status: str = Field(default="ready")
    api_version: str = Field(default="v1")
    checks: Dict[str, str]


class VersionInfo(BaseModel):
    """API version discovery metadata."""

    api_version: str = Field(default="v1")
    prefix: str = Field(default="/api/v1")
    app_version: str
    docs_url: str
    redoc_url: str
    available_routes: List[str]
