"""MarketPrice and GroupListing ORM models."""

from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Date, DateTime, Enum as SAEnum, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin
from src.models.enums import ListingStatus

if TYPE_CHECKING:
    from src.models.user import User


class MarketPrice(TimestampMixin, Base):
    """Historical and daily mandi commodity prices across Indian markets."""

    __tablename__ = "market_prices"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    crop_name: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    variety: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    state: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    district: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    mandi_name: Mapped[str] = mapped_column(String(120), nullable=False)
    min_price_per_quintal: Mapped[float] = mapped_column(Float, nullable=False)
    max_price_per_quintal: Mapped[float] = mapped_column(Float, nullable=False)
    modal_price_per_quintal: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str] = mapped_column(String(30), default="INR/quintal", nullable=False)
    price_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    source: Mapped[str] = mapped_column(String(80), default="AGMARKNET", nullable=False)


class GroupListing(TimestampMixin, Base):
    """Collective farmer produce listing for aggregated buyer negotiation."""

    __tablename__ = "group_listings"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    creator_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    crop_name: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    variety: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    quantity_quintals: Mapped[float] = mapped_column(Float, nullable=False)
    target_price_per_quintal: Mapped[float] = mapped_column(Float, nullable=False)
    min_contribution_quintals: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    state: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    district: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    status: Mapped[ListingStatus] = mapped_column(
        SAEnum(ListingStatus, name="listing_status", native_enum=False),
        default=ListingStatus.OPEN,
        index=True,
        nullable=False,
    )
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    creator: Mapped["User"] = relationship(back_populates="group_listings")
