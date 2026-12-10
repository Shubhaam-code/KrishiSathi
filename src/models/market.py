"""MarketPrice and GroupListing ORM models."""

from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, Date, DateTime, Enum as SAEnum, Float, ForeignKey, String, Text, UniqueConstraint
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
    members: Mapped[list["GroupListingMember"]] = relationship(
        back_populates="listing", cascade="all, delete-orphan"
    )
    messages: Mapped[list["GroupMessage"]] = relationship(
        back_populates="listing", cascade="all, delete-orphan"
    )
    notifications: Mapped[list["GroupNotification"]] = relationship(
        back_populates="listing", cascade="all, delete-orphan"
    )


class GroupListingMember(TimestampMixin, Base):
    """One farmer's active produce contribution to a group listing."""

    __tablename__ = "group_listing_members"
    __table_args__ = (
        UniqueConstraint("listing_id", "farmer_id", name="uq_group_member_listing_farmer"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    listing_id: Mapped[int] = mapped_column(
        ForeignKey("group_listings.id", ondelete="CASCADE"), index=True, nullable=False
    )
    farmer_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    quantity_quintals: Mapped[float] = mapped_column(Float, nullable=False)

    listing: Mapped["GroupListing"] = relationship(back_populates="members")
    farmer: Mapped["User"] = relationship(back_populates="group_memberships")


class GroupMessage(TimestampMixin, Base):
    """A message visible only to members of its group listing."""

    __tablename__ = "group_messages"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    listing_id: Mapped[int] = mapped_column(
        ForeignKey("group_listings.id", ondelete="CASCADE"), index=True, nullable=False
    )
    sender_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    body: Mapped[str] = mapped_column(Text, nullable=False)

    listing: Mapped["GroupListing"] = relationship(back_populates="messages")
    sender: Mapped["User"] = relationship(back_populates="group_messages")


class GroupNotification(TimestampMixin, Base):
    """Persisted in-app notification for a group participant."""

    __tablename__ = "group_notifications"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    listing_id: Mapped[int] = mapped_column(
        ForeignKey("group_listings.id", ondelete="CASCADE"), index=True, nullable=False
    )
    recipient_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    message: Mapped[str] = mapped_column(String(300), nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    listing: Mapped["GroupListing"] = relationship(back_populates="notifications")
    recipient: Mapped["User"] = relationship(back_populates="group_notifications")
