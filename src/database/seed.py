"""Idempotent database seeding script for local development and demos."""

from __future__ import annotations

import asyncio
import logging
from datetime import date
from typing import Dict, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import (
    Base,
    Crop,
    CropSeason,
    Farm,
    MarketPrice,
    SensorReading,
    User,
    UserRole,
)
from src.database.session import DatabaseManager

logger = logging.getLogger("krishisathi.seed")


async def seed_database(session: AsyncSession) -> Dict[str, int]:
    """Insert baseline sample users, farms, crops, sensors, and market prices if missing."""
    counts = {"users": 0, "farms": 0, "crops": 0, "sensor_readings": 0, "market_prices": 0}

    farmer = await session.scalar(select(User).where(User.email == "farmer.demo@krishisathi.in"))
    if farmer is None:
        farmer = User(
            full_name="Aarav Patel",
            email="farmer.demo@krishisathi.in",
            phone="+919811112222",
            password_hash="demo_hash_replace_in_auth",
            role=UserRole.FARMER,
            state="Madhya Pradesh",
            district="Bhopal",
            preferred_language="hi",
        )
        session.add(farmer)
        await session.flush()
        counts["users"] += 1

    buyer = await session.scalar(select(User).where(User.email == "buyer.demo@krishisathi.in"))
    if buyer is None:
        buyer = User(
            full_name="Kisan Agro Procurement",
            email="buyer.demo@krishisathi.in",
            phone="+919822223333",
            password_hash="demo_hash_replace_in_auth",
            role=UserRole.BUYER,
            state="Madhya Pradesh",
            district="Indore",
            preferred_language="en",
        )
        session.add(buyer)
        await session.flush()
        counts["users"] += 1

    farm = await session.scalar(
        select(Farm).where(Farm.owner_id == farmer.id, Farm.name == "Narmada Green Plot")
    )
    if farm is None:
        farm = Farm(
            owner_id=farmer.id,
            name="Narmada Green Plot",
            state="Madhya Pradesh",
            district="Bhopal",
            village="Sehore Road",
            area_acres=5.0,
            soil_type="Black_Soil",
            latitude=23.2599,
            longitude=77.4126,
        )
        session.add(farm)
        await session.flush()
        counts["farms"] += 1

    crop = await session.scalar(
        select(Crop).where(Crop.farm_id == farm.id, Crop.crop_name == "Wheat")
    )
    if crop is None:
        crop = Crop(
            farm_id=farm.id,
            crop_name="Wheat",
            variety="Lokwan",
            season=CropSeason.RABI,
            sowing_date=date(2026, 11, 12),
            area_acres=3.5,
        )
        session.add(crop)
        counts["crops"] += 1

    existing_sensor = await session.scalar(
        select(SensorReading).where(
            SensorReading.farm_id == farm.id,
            SensorReading.sensor_id == "SEED-NODE-01",
        )
    )
    if existing_sensor is None:
        session.add(
            SensorReading(
                farm_id=farm.id,
                sensor_id="SEED-NODE-01",
                soil_moisture=38.5,
                soil_ph=7.1,
                temperature_c=23.4,
                humidity_pct=58.0,
                nitrogen_ppm=95.0,
                phosphorus_ppm=42.0,
                potassium_ppm=175.0,
                rainfall_mm=2.0,
            )
        )
        counts["sensor_readings"] += 1

    seed_prices = [
        ("Wheat", "Lokwan", "Madhya Pradesh", "Bhopal", "Bhopal Krishi Upaj Mandi", 2280.0, 2510.0, 2410.0),
        ("Rice", "Basmati", "Punjab", "Amritsar", "Amritsar Grain Mandi", 3450.0, 3920.0, 3720.0),
        ("Tomato", "Hybrid", "Maharashtra", "Nashik", "Lasalgaon Mandi", 1200.0, 1850.0, 1550.0),
    ]
    today = date(2026, 12, 4)
    for crop_name, variety, state, district, mandi, p_min, p_max, p_modal in seed_prices:
        existing_price = await session.scalar(
            select(MarketPrice).where(
                MarketPrice.crop_name == crop_name,
                MarketPrice.mandi_name == mandi,
                MarketPrice.price_date == today,
            )
        )
        if existing_price is None:
            session.add(
                MarketPrice(
                    crop_name=crop_name,
                    variety=variety,
                    state=state,
                    district=district,
                    mandi_name=mandi,
                    min_price_per_quintal=p_min,
                    max_price_per_quintal=p_max,
                    modal_price_per_quintal=p_modal,
                    price_date=today,
                )
            )
            counts["market_prices"] += 1

    await session.commit()
    return counts


async def run_seed(database_url: Optional[str] = None) -> Dict[str, int]:
    """Ensure tables exist and run seed_database against the target database."""
    manager = DatabaseManager(database_url=database_url)
    try:
        async with manager.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        async with manager.session_factory() as session:
            return await seed_database(session)
    finally:
        await manager.dispose()


def main() -> None:
    """CLI entry point for seeding the database."""
    logging.basicConfig(level=logging.INFO)
    inserted = asyncio.run(run_seed())
    logger.info("Seed completed (inserted records): %s", inserted)


if __name__ == "__main__":
    main()
