"""User ORM model for farmers, buyers, and administrators."""

from __future__ import annotations

from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, Enum as SAEnum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin
from src.models.enums import UserRole

if TYPE_CHECKING:
    from src.models.disease_scan import DiseaseScan
    from src.models.buyer import BuyerProfile
    from src.models.farm import Farm
    from src.models.market import GroupListing, GroupListingMember, GroupMessage, GroupNotification
    from src.models.recommendation import Recommendation


class User(TimestampMixin, Base):
    """Platform user representing a farmer, buyer, or admin."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    auth_user_id: Mapped[Optional[str]] = mapped_column(String(36), unique=True, index=True, nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(20), unique=True, nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        SAEnum(UserRole, name="user_role", native_enum=False),
        default=UserRole.FARMER,
        nullable=False,
    )
    state: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    district: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    preferred_language: Mapped[str] = mapped_column(String(5), default="en", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    farms: Mapped[List["Farm"]] = relationship(
        back_populates="owner",
        cascade="all, delete-orphan",
    )
    disease_scans: Mapped[List["DiseaseScan"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
    recommendations: Mapped[List["Recommendation"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
    group_listings: Mapped[List["GroupListing"]] = relationship(
        back_populates="creator",
        cascade="all, delete-orphan",
    )
    buyer_profile: Mapped[Optional["BuyerProfile"]] = relationship(
        back_populates="user", cascade="all, delete-orphan", uselist=False
    )
    group_memberships: Mapped[List["GroupListingMember"]] = relationship(
        back_populates="farmer", cascade="all, delete-orphan"
    )
    group_messages: Mapped[List["GroupMessage"]] = relationship(
        back_populates="sender", cascade="all, delete-orphan"
    )
    group_notifications: Mapped[List["GroupNotification"]] = relationship(
        back_populates="recipient", cascade="all, delete-orphan"
    )
