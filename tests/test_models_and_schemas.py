"""Tests for SQLAlchemy ORM models, relationships, Pydantic schemas, and Alembic."""

from __future__ import annotations

import asyncio
import sqlite3
from datetime import date
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import CheckConstraint, create_engine, inspect
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import selectinload

from src.models import (
    Crop,
    CropProductOption,
    CropSeason,
    DiseaseScan,
    Farm,
    GroupListing,
    ListingStatus,
    MarketPrice,
    Recommendation,
    RecommendationCategory,
    SensorReading,
    User,
    UserRole,
)
from src.models.init_db import init_database
from src.models.schemas import (
    CropRead,
    DiseaseScanRead,
    FarmRead,
    GroupListingRead,
    MarketPriceRead,
    RecommendationRead,
    SensorReadingRead,
    UserCreate,
    UserRead,
)


def test_init_database_creates_all_tables(tmp_path: Path) -> None:
    """init_database creates all domain tables on a fresh database."""
    db_file = tmp_path / "init_test.db"
    db_url = f"sqlite+aiosqlite:///{db_file}"

    tables = asyncio.run(init_database(db_url))
    assert tables == [
        "buyer_crop_requirements",
        "buyer_profiles",
        "crop_product_options",
        "crops",
        "disease_scans",
        "farms",
        "group_listing_members",
        "group_listings",
        "group_messages",
        "group_notifications",
        "market_prices",
        "recommendations",
        "sensor_readings",
        "users",
    ]

    async def _inspect_tables() -> list[str]:
        engine = create_async_engine(db_url)
        try:
            async with engine.connect() as conn:
                return await conn.run_sync(lambda sync_conn: inspect(sync_conn).get_table_names())
        finally:
            await engine.dispose()

    created = asyncio.run(_inspect_tables())
    assert set(tables).issubset(set(created))


def test_orm_models_relationships_and_schemas(tmp_path: Path) -> None:
    """All ORM models persist, resolve relationships, and serialize to Pydantic schemas."""
    db_url = f"sqlite+aiosqlite:///{tmp_path / 'orm_test.db'}"
    asyncio.run(init_database(db_url))

    async def _exercise_models() -> None:
        engine = create_async_engine(db_url)
        session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
        try:
            async with session_factory() as session:
                user_in = UserCreate(
                    full_name="Ramesh Kumar",
                    email="ramesh@example.com",
                    phone="+919876543210",
                    password="strongpassword123",
                    role=UserRole.FARMER,
                    state="Uttar Pradesh",
                    district="Lucknow",
                )
                user = User(
                    full_name=user_in.full_name,
                    email=user_in.email,
                    phone=user_in.phone,
                    password_hash="hashed_pw_placeholder",
                    role=user_in.role,
                    state=user_in.state,
                    district=user_in.district,
                    preferred_language=user_in.preferred_language,
                )
                session.add(user)
                await session.flush()

                farm = Farm(
                    owner_id=user.id,
                    name="East Plot",
                    state="Uttar Pradesh",
                    district="Lucknow",
                    area_acres=4.5,
                    soil_type="Alluvial_Soil",
                )
                session.add(farm)
                await session.flush()

                crop = Crop(
                    farm_id=farm.id,
                    crop_name="Wheat",
                    variety="HD-2967",
                    season=CropSeason.RABI,
                    sowing_date=date(2026, 11, 10),
                    area_acres=2.5,
                )
                session.add(crop)
                await session.flush()

                scan = DiseaseScan(
                    user_id=user.id,
                    farm_id=farm.id,
                    crop_id=crop.id,
                    image_path="uploads/leaf_01.jpg",
                    predicted_class="Wheat___Yellow_Rust",
                    confidence=0.94,
                    is_uncertain=False,
                    top_k_predictions=[{"class": "Wheat___Yellow_Rust", "confidence": 0.94}],
                    advisory_payload={"summary": "Apply propiconazole if severe."},
                    language="en",
                )
                reading = SensorReading(
                    farm_id=farm.id,
                    sensor_id="ESP32-NODE-01",
                    soil_moisture=42.5,
                    soil_ph=6.8,
                    temperature_c=24.0,
                    humidity_pct=65.0,
                    nitrogen_ppm=110.0,
                    phosphorus_ppm=45.0,
                    potassium_ppm=160.0,
                )
                rec = Recommendation(
                    user_id=user.id,
                    farm_id=farm.id,
                    crop_id=crop.id,
                    category=RecommendationCategory.FERTILIZER,
                    title="Top dressing schedule",
                    summary="Apply urea split dose after first irrigation.",
                    details_json={"urea_kg_per_acre": 25},
                    confidence_score=0.91,
                )
                price = MarketPrice(
                    crop_name="Wheat",
                    variety="Dara",
                    state="Uttar Pradesh",
                    district="Lucknow",
                    mandi_name="Lucknow Mandi",
                    min_price_per_quintal=2250.0,
                    max_price_per_quintal=2420.0,
                    modal_price_per_quintal=2340.0,
                    price_date=date(2026, 12, 4),
                )
                listing = GroupListing(
                    creator_id=user.id,
                    crop_name="Wheat",
                    quantity_quintals=120.0,
                    target_price_per_quintal=2450.0,
                    state="Uttar Pradesh",
                    district="Lucknow",
                    status=ListingStatus.OPEN,
                )

                session.add_all([scan, reading, rec, price, listing])
                await session.commit()

                loaded_user = await session.scalar(
                    User.__table__.select().where(User.id == user.id)
                )
                assert loaded_user is not None

                from sqlalchemy import select

                user_with_rels = await session.scalar(
                    select(User)
                    .options(
                        selectinload(User.farms).selectinload(Farm.crops),
                        selectinload(User.disease_scans),
                        selectinload(User.recommendations),
                        selectinload(User.group_listings),
                    )
                    .where(User.id == user.id)
                )
                assert user_with_rels is not None
                assert len(user_with_rels.farms) == 1
                assert user_with_rels.farms[0].crops[0].crop_name == "Wheat"
                assert len(user_with_rels.disease_scans) == 1
                assert len(user_with_rels.recommendations) == 1
                assert len(user_with_rels.group_listings) == 1

                assert UserRead.model_validate(user_with_rels).email == "ramesh@example.com"
                assert FarmRead.model_validate(farm).name == "East Plot"
                assert CropRead.model_validate(crop).season == CropSeason.RABI
                assert DiseaseScanRead.model_validate(scan).confidence == 0.94
                assert SensorReadingRead.model_validate(reading).soil_ph == 6.8
                assert RecommendationRead.model_validate(rec).category == RecommendationCategory.FERTILIZER
                assert MarketPriceRead.model_validate(price).modal_price_per_quintal == 2340.0
                assert GroupListingRead.model_validate(listing).status == ListingStatus.OPEN
        finally:
            await engine.dispose()

    asyncio.run(_exercise_models())


def test_alembic_upgrade_and_downgrade(tmp_path: Path) -> None:
    """Alembic migrations cleanly upgrade to head and downgrade to base."""
    db_file = tmp_path / "alembic_test.db"
    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", f"sqlite+aiosqlite:///{db_file}")

    command.upgrade(alembic_cfg, "head")
    assert db_file.exists()

    command.downgrade(alembic_cfg, "base")


def test_group_selling_migration_preserves_existing_listing_totals(tmp_path: Path) -> None:
    """Existing listings become creator contributions when membership is introduced."""
    db_file = tmp_path / "group_listing_backfill.db"
    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", f"sqlite+aiosqlite:///{db_file}")
    command.upgrade(alembic_cfg, "0003")
    timestamp = "2026-12-10 00:00:00"
    with sqlite3.connect(db_file) as connection:
        connection.execute(
            """INSERT INTO users
               (id, full_name, email, password_hash, role, preferred_language, is_active, created_at, updated_at)
               VALUES (1, 'Legacy Farmer', 'legacy@example.com', 'hash', 'FARMER', 'en', 1, ?, ?)""",
            (timestamp, timestamp),
        )
        connection.execute(
            """INSERT INTO group_listings
               (id, creator_id, crop_name, quantity_quintals, target_price_per_quintal,
                min_contribution_quintals, state, district, status, created_at, updated_at)
               VALUES (1, 1, 'Wheat', 12, 2100, 1, 'Madhya Pradesh', 'Bhopal',
                'OPEN', ?, ?)""",
            (timestamp, timestamp),
        )

    command.upgrade(alembic_cfg, "head")
    with sqlite3.connect(db_file) as connection:
        member = connection.execute(
            "SELECT listing_id, farmer_id, quantity_quintals FROM group_listing_members"
        ).fetchone()
    assert member == (1, 1, 12.0)


def test_value_addition_migration_seeds_documented_product_options(tmp_path: Path) -> None:
    db_file = tmp_path / "value_addition.db"
    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", f"sqlite+aiosqlite:///{db_file}")
    command.upgrade(alembic_cfg, "head")
    with sqlite3.connect(db_file) as connection:
        count = connection.execute("SELECT COUNT(*) FROM crop_product_options").fetchone()[0]
        wheat = connection.execute(
            "SELECT product_name, output_yield_pct, estimate_basis FROM crop_product_options WHERE crop_name = 'Wheat' ORDER BY product_name"
        ).fetchall()
    assert count == 11
    assert {item[0] for item in wheat} == {"Wheat flour", "Wheat semolina"}
    assert all(0 < item[1] <= 100 and "Illustrative" in item[2] for item in wheat)

    command.downgrade(alembic_cfg, "0004")
    with sqlite3.connect(db_file) as connection:
        table = connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='crop_product_options'"
        ).fetchone()
    assert table is None

    command.upgrade(alembic_cfg, "head")
    with sqlite3.connect(db_file) as connection:
        restored_count = connection.execute("SELECT COUNT(*) FROM crop_product_options").fetchone()[0]
    assert restored_count == 11
    engine = create_engine(f"sqlite:///{db_file}")
    try:
        migrated_checks = {
            item["name"] for item in inspect(engine).get_check_constraints("crop_product_options")
        }
    finally:
        engine.dispose()
    model_checks = {
        constraint.name
        for constraint in CropProductOption.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    }
    assert migrated_checks == model_checks
