"""Buyer procurement profile and matching behavior tests."""

from __future__ import annotations

import asyncio
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.models import Base, BuyerCropRequirement, BuyerProfile, User, UserRole
from src.modules.buyer_recommendation.schemas import BuyerRecommendationRequest
from src.modules.buyer_recommendation.service import distance_km, recommend_buyers


def test_haversine_distance_is_reasonable() -> None:
    """Bhopal to Indore is roughly 170 km by straight-line distance."""
    distance = distance_km(23.2599, 77.4126, 22.7196, 75.8577)
    assert 160 < distance < 180


def test_recommendations_filter_crop_quantity_and_rank_by_proximity(tmp_path: Path) -> None:
    """Only eligible buyers are returned, with nearer matches ranked first."""
    db_url = f"sqlite+aiosqlite:///{tmp_path / 'buyers.db'}"

    async def _exercise() -> None:
        engine = create_async_engine(db_url)
        factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
        try:
            async with engine.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)
            async with factory() as session:
                near_user = User(
                    full_name="Nearby Grain Buyer", email="near@example.com",
                    password_hash="unused", role=UserRole.BUYER, phone="+919900000001",
                )
                far_user = User(
                    full_name="Far Grain Buyer", email="far@example.com",
                    password_hash="unused", role=UserRole.BUYER, phone="+919900000002",
                )
                wrong_crop_user = User(
                    full_name="Rice Buyer", email="rice@example.com",
                    password_hash="unused", role=UserRole.BUYER,
                )
                session.add_all([near_user, far_user, wrong_crop_user])
                await session.flush()
                near = BuyerProfile(
                    user_id=near_user.id, state="Madhya Pradesh", district="Bhopal",
                    latitude=23.26, longitude=77.42, max_distance_km=100,
                    requirements=[BuyerCropRequirement(
                        crop_name="Wheat", variety="Lokwan", min_quantity_quintals=10,
                        max_quantity_quintals=100, min_price_per_quintal=2200,
                    )],
                )
                far = BuyerProfile(
                    user_id=far_user.id, state="Madhya Pradesh", district="Indore",
                    latitude=22.72, longitude=75.86, max_distance_km=300,
                    requirements=[BuyerCropRequirement(
                        crop_name="Wheat", min_quantity_quintals=5,
                        max_quantity_quintals=200,
                    )],
                )
                wrong_crop = BuyerProfile(
                    user_id=wrong_crop_user.id, state="Madhya Pradesh", district="Bhopal",
                    requirements=[BuyerCropRequirement(
                        crop_name="Rice", min_quantity_quintals=1,
                        max_quantity_quintals=100,
                    )],
                )
                session.add_all([near, far, wrong_crop])
                await session.commit()

                request = BuyerRecommendationRequest(
                    crop_name="Wheat", variety="Lokwan", quantity_quintals=50,
                    state="Madhya Pradesh", district="Bhopal",
                    latitude=23.2599, longitude=77.4126,
                )
                matches = await recommend_buyers(session, request)
                assert [match["buyer_name"] for match in matches] == [
                    "Nearby Grain Buyer", "Far Grain Buyer"
                ]
                assert matches[0]["distance_km"] < matches[1]["distance_km"]
                assert all(match["match_score"] > 0 for match in matches)
        finally:
            await engine.dispose()

    asyncio.run(_exercise())


def test_recommendations_fallback_to_locality_without_coordinates(tmp_path: Path) -> None:
    """When farmer coordinates are absent, same-district/state matching is used."""
    db_url = f"sqlite+aiosqlite:///{tmp_path / 'buyers_locality.db'}"

    async def _exercise() -> None:
        engine = create_async_engine(db_url)
        factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
        try:
            async with engine.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)
            async with factory() as session:
                for name, district in (("Same District", "Bhopal"), ("Other District", "Indore")):
                    user = User(
                        full_name=name, email=f"{district.lower()}@example.com",
                        password_hash="unused", role=UserRole.BUYER,
                    )
                    profile = BuyerProfile(
                        user=user, state="Madhya Pradesh", district=district,
                        requirements=[BuyerCropRequirement(
                            crop_name="Tomato", min_quantity_quintals=1,
                            max_quantity_quintals=30,
                        )],
                    )
                    session.add(profile)
                await session.commit()
                matches = await recommend_buyers(
                    session,
                    BuyerRecommendationRequest(
                        crop_name="Tomato", quantity_quintals=10,
                        state="Madhya Pradesh", district="Bhopal",
                    ),
                )
                assert len(matches) == 2
                assert matches[0]["buyer_name"] == "Same District"
                assert all(match["distance_km"] is None for match in matches)
        finally:
            await engine.dispose()

    asyncio.run(_exercise())
