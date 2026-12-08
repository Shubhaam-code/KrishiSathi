"""Tests for PostgreSQL pooling config, session management, and seeding."""

from __future__ import annotations

import asyncio
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.pool import NullPool

from src.core.config import Settings
from src.database import DatabaseManager, build_engine_kwargs, is_postgres_url
from src.database.seed import run_seed
from src.models import Base, MarketPrice, User


def test_postgres_pool_configuration() -> None:
    """PostgreSQL URLs configure asyncpg pool bounds; SQLite uses NullPool."""
    settings = Settings(
        db_pool_size=15,
        db_max_overflow=25,
        db_pool_timeout=45,
        db_pool_recycle=900,
    )

    pg_url = "postgresql+asyncpg://postgres:postgres@localhost:5432/krishisathi"
    assert is_postgres_url(pg_url) is True
    pg_kwargs = build_engine_kwargs(settings, pg_url)
    assert pg_kwargs["pool_size"] == 15
    assert pg_kwargs["max_overflow"] == 25
    assert pg_kwargs["pool_timeout"] == 45
    assert pg_kwargs["pool_recycle"] == 900
    assert pg_kwargs["pool_pre_ping"] is True

    sqlite_url = "sqlite+aiosqlite:///./test.db"
    assert is_postgres_url(sqlite_url) is False
    sqlite_kwargs = build_engine_kwargs(settings, sqlite_url)
    assert sqlite_kwargs["poolclass"] is NullPool


def test_database_manager_session_scope_and_health(tmp_path: Path) -> None:
    """DatabaseManager commits, rolls back on failure, and probes connectivity."""
    db_url = f"sqlite+aiosqlite:///{tmp_path / 'manager_test.db'}"
    manager = DatabaseManager(database_url=db_url)

    async def _exercise() -> None:
        try:
            async with manager.engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)

            assert await manager.check_connection() is True

            async with manager.session_scope() as session:
                session.add(
                    User(
                        full_name="Committed User",
                        email="commit@example.com",
                        password_hash="hash1",
                    )
                )

            try:
                async with manager.session_scope() as session:
                    session.add(
                        User(
                            full_name="Rolled Back User",
                            email="rollback@example.com",
                            password_hash="hash2",
                        )
                    )
                    raise RuntimeError("simulated error")
            except RuntimeError:
                pass

            async with manager.session_factory() as session:
                emails = (await session.scalars(select(User.email))).all()
                assert emails == ["commit@example.com"]
        finally:
            await manager.dispose()

    asyncio.run(_exercise())


def test_seed_database_is_idempotent(tmp_path: Path) -> None:
    """Running seed_database multiple times inserts baseline records once."""
    db_url = f"sqlite+aiosqlite:///{tmp_path / 'seed_test.db'}"

    first_run = asyncio.run(run_seed(db_url))
    assert first_run["users"] == 2
    assert first_run["farms"] == 1
    assert first_run["crops"] == 1
    assert first_run["sensor_readings"] == 1
    assert first_run["market_prices"] == 3

    second_run = asyncio.run(run_seed(db_url))
    assert second_run == {
        "users": 0,
        "farms": 0,
        "crops": 0,
        "sensor_readings": 0,
        "market_prices": 0,
    }

    async def _count_prices() -> int:
        manager = DatabaseManager(database_url=db_url)
        try:
            async with manager.session_factory() as session:
                return int(await session.scalar(select(func.count(MarketPrice.id))) or 0)
        finally:
            await manager.dispose()

    assert asyncio.run(_count_prices()) == 3
