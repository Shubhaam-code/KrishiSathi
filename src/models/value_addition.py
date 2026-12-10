"""Crop processing options and transparent reference economics."""

from __future__ import annotations

from typing import Optional

from sqlalchemy import CheckConstraint, Float, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, TimestampMixin


class CropProductOption(TimestampMixin, Base):
    """A documented processing path from a raw crop to a marketable product."""

    __tablename__ = "crop_product_options"
    __table_args__ = (
        UniqueConstraint("crop_name", "product_name", name="uq_crop_product_options_crop_product"),
        CheckConstraint("output_yield_pct > 0 AND output_yield_pct <= 100", name="valid_output_yield_pct"),
        CheckConstraint("processing_cost_per_quintal_inr >= 0", name="nonnegative_processing_cost"),
        CheckConstraint("equipment_cost_inr >= 0", name="nonnegative_equipment_cost"),
        CheckConstraint("indicative_price_per_quintal_inr > 0", name="positive_indicative_price"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    crop_name: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    product_name: Mapped[str] = mapped_column(String(120), nullable=False)
    processing_method: Mapped[str] = mapped_column(String(120), nullable=False)
    method_description: Mapped[str] = mapped_column(Text, nullable=False)
    output_yield_pct: Mapped[float] = mapped_column(Float, nullable=False)
    processing_cost_per_quintal_inr: Mapped[float] = mapped_column(Float, nullable=False)
    equipment_cost_inr: Mapped[float] = mapped_column(Float, nullable=False)
    indicative_price_per_quintal_inr: Mapped[float] = mapped_column(Float, nullable=False)
    market_opportunity: Mapped[str] = mapped_column(Text, nullable=False)
    estimate_basis: Mapped[Optional[str]] = mapped_column(String(240), nullable=True)
