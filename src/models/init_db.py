"""Database schema initialization CLI script."""

from __future__ import annotations

import asyncio
import logging
from typing import Optional

from sqlalchemy.ext.asyncio import create_async_engine

from src.core.config import get_settings
from src.models import Base

logger = logging.getLogger("krishisathi.init_db")


async def init_database(database_url: Optional[str] = None) -> list[str]:
    """Create all ORM tables in the target database and return table names."""
    settings = get_settings()
    target_url = database_url or settings.database_url
    engine = create_async_engine(target_url, echo=settings.sql_echo)
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        return sorted(Base.metadata.tables.keys())
    finally:
        await engine.dispose()


def main() -> None:
    """CLI entry point for initializing the database schema."""
    logging.basicConfig(level=logging.INFO)
    tables = asyncio.run(init_database())
    logger.info("Initialized database tables: %s", ", ".join(tables))


if __name__ == "__main__":
    main()
