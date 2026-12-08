"""Recommendation ORM model for storing generated advisories across modules."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, Optional

from sqlalchemy import JSON, Enum as SAEnum, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin
from src.models.enums import RecommendationCategory

if TYPE_CHECKING:
    from src.models.farm import Crop, Farm
    from src.models.user import User


class Recommendation(TimestampMixin, Base):
    """Actionable agricultural recommendation generated for a farmer or farm."""

    __tablename__ = "recommendations"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    farm_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("farms.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    crop_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("crops.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    category: Mapped[RecommendationCategory] = mapped_column(
        SAEnum(RecommendationCategory, name="recommendation_category", native_enum=False),
        index=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    details_json: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    confidence_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    language: Mapped[str] = mapped_column(String(5), default="en", nullable=False)

    user: Mapped["User"] = relationship(back_populates="recommendations")
    farm: Mapped[Optional["Farm"]] = relationship(back_populates="recommendations")
    crop: Mapped[Optional["Crop"]] = relationship(back_populates="recommendations")
