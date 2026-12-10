"""Buyer profiles and crop procurement requirements."""

from __future__ import annotations

from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Float, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from src.models.user import User


class BuyerProfile(TimestampMixin, Base):
    """Procurement location and delivery radius for a buyer account."""

    __tablename__ = "buyer_profiles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True, nullable=False
    )
    state: Mapped[str] = mapped_column(String(80), nullable=False)
    district: Mapped[str] = mapped_column(String(80), nullable=False)
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    max_distance_km: Mapped[float] = mapped_column(Float, default=100.0, nullable=False)

    user: Mapped["User"] = relationship(back_populates="buyer_profile")
    requirements: Mapped[List["BuyerCropRequirement"]] = relationship(
        back_populates="buyer_profile", cascade="all, delete-orphan"
    )


class BuyerCropRequirement(TimestampMixin, Base):
    """Crop, variety, and quantity a buyer is willing to procure."""

    __tablename__ = "buyer_crop_requirements"
    __table_args__ = (
        UniqueConstraint("buyer_profile_id", "crop_name", "variety", name="uq_buyer_crop_variety"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    buyer_profile_id: Mapped[int] = mapped_column(
        ForeignKey("buyer_profiles.id", ondelete="CASCADE"), index=True, nullable=False
    )
    crop_name: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    variety: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    min_quantity_quintals: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    max_quantity_quintals: Mapped[float] = mapped_column(Float, nullable=False)
    min_price_per_quintal: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    buyer_profile: Mapped["BuyerProfile"] = relationship(back_populates="requirements")
