"""Database engine configuration and PostgreSQL connection pooling helpers."""

from __future__ import annotations

from typing import Any, Dict

from sqlalchemy.pool import NullPool

from src.core.config import Settings


def is_postgres_url(database_url: str) -> bool:
    """Return True when the configured URL targets PostgreSQL."""
    return database_url.startswith("postgresql")


def build_engine_kwargs(settings: Settings, database_url: str | None = None) -> Dict[str, Any]:
    """Build SQLAlchemy async engine arguments tailored to the target dialect."""
    url = database_url or settings.database_url
    kwargs: Dict[str, Any] = {
        "echo": settings.sql_echo,
        "pool_pre_ping": True,
    }
    if is_postgres_url(url):
        kwargs.update(
            {
                "pool_size": settings.db_pool_size,
                "max_overflow": settings.db_max_overflow,
                "pool_timeout": settings.db_pool_timeout,
                "pool_recycle": settings.db_pool_recycle,
            }
        )
    else:
        kwargs["poolclass"] = NullPool
    return kwargs
