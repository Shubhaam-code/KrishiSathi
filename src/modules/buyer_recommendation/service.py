"""Deterministic crop, quantity, and proximity matching for buyers."""

from __future__ import annotations

from math import asin, cos, radians, sin, sqrt
from math import inf
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models import BuyerCropRequirement, BuyerProfile, User, UserRole
from src.modules.buyer_recommendation.schemas import (
    BuyerProfileCreate,
    BuyerRecommendationRequest,
)


async def get_buyer_domain_user(session: AsyncSession, auth_user_id: str) -> Optional[User]:
    """Resolve the existing JWT identity to its SQLAlchemy buyer account."""
    user = await session.scalar(
        select(User).where(
            User.auth_user_id == auth_user_id,
            User.role == UserRole.BUYER,
            User.is_active.is_(True),
        )
    )
    return user


def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance using the Haversine formula."""
    phi1, phi2 = radians(lat1), radians(lat2)
    d_phi, d_lambda = radians(lat2 - lat1), radians(lon2 - lon1)
    value = sin(d_phi / 2) ** 2 + cos(phi1) * cos(phi2) * sin(d_lambda / 2) ** 2
    return 6371.0088 * 2 * asin(sqrt(value))


async def create_buyer_profile(
    session: AsyncSession, buyer_user_id: int, payload: BuyerProfileCreate
) -> BuyerProfile:
    """Create a procurement profile and its crop requirements."""
    user = await session.get(User, buyer_user_id)
    if user is None or user.role != UserRole.BUYER or not user.is_active:
        raise ValueError("active buyer account was not found")
    existing = await session.scalar(
        select(BuyerProfile).where(BuyerProfile.user_id == user.id)
    )
    if existing is not None:
        raise RuntimeError("buyer profile already exists")

    profile = BuyerProfile(
        user_id=user.id,
        state=payload.state.strip(),
        district=payload.district.strip(),
        latitude=payload.latitude,
        longitude=payload.longitude,
        max_distance_km=payload.max_distance_km,
        requirements=[BuyerCropRequirement(**item.model_dump()) for item in payload.requirements],
    )
    session.add(profile)
    await session.commit()
    await session.refresh(profile)
    return profile


async def update_buyer_profile(
    session: AsyncSession, buyer_user_id: int, payload: BuyerProfileCreate
) -> Optional[Dict[str, Any]]:
    """Replace an existing buyer profile and its procurement requirements."""
    profile = await session.scalar(
        select(BuyerProfile)
        .options(selectinload(BuyerProfile.requirements))
        .where(BuyerProfile.user_id == buyer_user_id)
    )
    if profile is None:
        return None
    profile.state = payload.state.strip()
    profile.district = payload.district.strip()
    profile.latitude = payload.latitude
    profile.longitude = payload.longitude
    profile.max_distance_km = payload.max_distance_km
    profile.requirements.clear()
    await session.flush()
    profile.requirements.extend(
        BuyerCropRequirement(**item.model_dump()) for item in payload.requirements
    )
    await session.commit()
    return await get_buyer_profile(session, buyer_user_id)


async def delete_buyer_profile(session: AsyncSession, buyer_user_id: int) -> bool:
    """Delete only the procurement profile belonging to the resolved buyer."""
    profile = await session.scalar(
        select(BuyerProfile).where(BuyerProfile.user_id == buyer_user_id)
    )
    if profile is None:
        return False
    await session.delete(profile)
    await session.commit()
    return True


def _buyer_payload(profile: BuyerProfile) -> Dict[str, Any]:
    return {
        "id": profile.id,
        "buyer_user_id": profile.user_id,
        "buyer_name": profile.user.full_name,
        "contact_phone": profile.user.phone,
        "state": profile.state,
        "district": profile.district,
        "latitude": profile.latitude,
        "longitude": profile.longitude,
        "max_distance_km": profile.max_distance_km,
        "requirements": [
            {
                "id": requirement.id,
                "crop_name": requirement.crop_name,
                "variety": requirement.variety,
                "min_quantity_quintals": requirement.min_quantity_quintals,
                "max_quantity_quintals": requirement.max_quantity_quintals,
                "min_price_per_quintal": requirement.min_price_per_quintal,
            }
            for requirement in profile.requirements
        ],
    }


async def get_buyer_profile(session: AsyncSession, buyer_user_id: int) -> Optional[Dict[str, Any]]:
    profile = await session.scalar(
        select(BuyerProfile)
        .options(selectinload(BuyerProfile.user), selectinload(BuyerProfile.requirements))
        .where(BuyerProfile.user_id == buyer_user_id)
    )
    return _buyer_payload(profile) if profile else None


async def recommend_buyers(
    session: AsyncSession, request: BuyerRecommendationRequest
) -> List[Dict[str, Any]]:
    """Return crop and quantity matches ranked by location and fit."""
    stmt = (
        select(BuyerCropRequirement)
        .join(BuyerProfile)
        .join(User, BuyerProfile.user_id == User.id)
        .options(
            selectinload(BuyerCropRequirement.buyer_profile).selectinload(BuyerProfile.user)
        )
        .where(
            User.role == UserRole.BUYER,
            User.is_active.is_(True),
            BuyerCropRequirement.crop_name.ilike(request.crop_name.strip()),
            BuyerCropRequirement.min_quantity_quintals <= request.quantity_quintals,
            BuyerCropRequirement.max_quantity_quintals >= request.quantity_quintals,
        )
    )
    if request.variety:
        stmt = stmt.where(
            (BuyerCropRequirement.variety.is_(None))
            | BuyerCropRequirement.variety.ilike(request.variety.strip())
        )
    requirements = (await session.scalars(stmt)).all()

    matches: List[Dict[str, Any]] = []
    for requirement in requirements:
        profile = requirement.buyer_profile
        buyer = profile.user
        distance: Optional[float] = None
        reasons = [f"Buys {requirement.crop_name}", "Quantity is within buyer's requested range"]

        if request.latitude is not None and profile.latitude is not None:
            distance = distance_km(
                request.latitude, request.longitude, profile.latitude, profile.longitude
            )
            if distance > profile.max_distance_km:
                continue
            reasons.append("Within buyer's delivery radius")
            proximity_score = max(0.0, 1.0 - distance / profile.max_distance_km)
        else:
            same_state = profile.state.casefold() == request.state.strip().casefold()
            same_district = same_state and profile.district.casefold() == request.district.strip().casefold()
            if not same_state:
                continue
            reasons.append("Same state" if not same_district else "Same district")
            proximity_score = 1.0 if same_district else 0.6

        quantity_span = requirement.max_quantity_quintals - requirement.min_quantity_quintals
        quantity_fit = (
            1.0
            if quantity_span == 0
            else 1.0 - abs(
                request.quantity_quintals
                - (requirement.min_quantity_quintals + requirement.max_quantity_quintals) / 2
            ) / (quantity_span / 2)
        )
        variety_bonus = 0.05 if requirement.variety else 0.0
        score = min(100.0, max(0.0, (0.65 * proximity_score + 0.35 * quantity_fit + variety_bonus) * 100))

        matches.append({
            "buyer_user_id": buyer.id,
            "buyer_name": buyer.full_name,
            "contact_phone": buyer.phone,
            "crop_name": requirement.crop_name,
            "matched_variety": requirement.variety,
            "min_quantity_quintals": requirement.min_quantity_quintals,
            "max_quantity_quintals": requirement.max_quantity_quintals,
            "min_price_per_quintal": requirement.min_price_per_quintal,
            "state": profile.state,
            "district": profile.district,
            "distance_km": round(distance, 2) if distance is not None else None,
            "match_score": round(score, 2),
            "match_reasons": reasons,
        })

    matches.sort(
        key=lambda item: (
            -item["match_score"],
            item["distance_km"] if item["distance_km"] is not None else inf,
            item["buyer_name"].casefold(),
        )
    )
    return matches[: request.limit]
