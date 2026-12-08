"""Disease scan ORM model for storing ML inference history."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, List, Optional

from sqlalchemy import JSON, Boolean, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from src.models.farm import Crop, Farm
    from src.models.user import User


class DiseaseScan(TimestampMixin, Base):
    """Recorded crop leaf disease detection prediction and advisory."""

    __tablename__ = "disease_scans"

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
    image_path: Mapped[str] = mapped_column(String(500), nullable=False)
    predicted_class: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    is_uncertain: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    top_k_predictions: Mapped[Optional[List[Dict[str, Any]]]] = mapped_column(JSON, nullable=True)
    advisory_payload: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    language: Mapped[str] = mapped_column(String(5), default="en", nullable=False)

    user: Mapped["User"] = relationship(back_populates="disease_scans")
    farm: Mapped[Optional["Farm"]] = relationship(back_populates="disease_scans")
    crop: Mapped[Optional["Crop"]] = relationship(back_populates="disease_scans")
