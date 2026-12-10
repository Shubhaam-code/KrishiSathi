"""Application settings loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the KrishiSathi FastAPI backend."""

    app_name: str = Field(default="KrishiSathi Backend API")
    app_description: str = Field(
        default=(
            "Modular RESTful backend API for KrishiSathi AI — connecting crop disease "
            "detection, soil analysis, market intelligence, and farmer advisory modules."
        )
    )
    app_version: str = Field(default="0.1.0")
    environment: str = Field(default="development")
    debug: bool = Field(default=True)

    api_v1_prefix: str = Field(default="/api/v1")
    docs_url: str = Field(default="/docs")
    redoc_url: str = Field(default="/redoc")
    openapi_url: str = Field(default="/openapi.json")

    cors_origins: List[str] = Field(
        default_factory=lambda: [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ]
    )

    log_level: str = Field(default="INFO")
    database_url: str = Field(default="sqlite+aiosqlite:///./krishisathi.db")
    sql_echo: bool = Field(default=False)
    db_pool_size: int = Field(default=10, ge=1)
    db_max_overflow: int = Field(default=20, ge=0)
    db_pool_timeout: int = Field(default=30, ge=1)
    db_pool_recycle: int = Field(default=1800, ge=60)
    redis_url: str = Field(default="redis://localhost:6379/0")
    cache_ttl_seconds: int = Field(default=300, ge=1)
    celery_broker_url: str = Field(default="redis://localhost:6379/1")
    celery_result_backend: str = Field(default="redis://localhost:6379/2")

    # JWT Authentication Settings
    jwt_secret_key: str = Field(default="", repr=False)
    jwt_algorithm: str = Field(default="HS256")
    jwt_access_token_expire_minutes: int = Field(default=30, ge=1)

    data_store_path: str = Field(default=".krishisathi-data.sqlite3")
    agmarknet_api_url: str = Field(default="https://api.agmarknet.gov.in/v1")
    market_data_freshness_minutes: int = Field(default=360, ge=1)
    market_data_lookback_days: int = Field(default=7, ge=0, le=31)
    openweathermap_api_key: str | None = Field(default=None)
    openweathermap_api_url: str = Field(default="https://api.openweathermap.org")
    weather_cache_ttl_seconds: int = Field(default=600, ge=1, le=86400)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()