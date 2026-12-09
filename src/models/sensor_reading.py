"""IoT and field sensor reading ORM model."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, Float, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from src.models.farm import Farm


class SensorReading(TimestampMixin, Base):
    """Environmental and soil nutrient telemetry captured for a farm."""

    __tablename__ = "sensor_readings"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    farm_id: Mapped[int] = mapped_column(
        ForeignKey("farms.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    sensor_id: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    soil_moisture: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    soil_ph: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    temperature_c: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    humidity_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    nitrogen_ppm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    phosphorus_ppm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    potassium_ppm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    rainfall_mm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        index=True,
        nullable=False,
    )

    farm: Mapped["Farm"] = relationship(back_populates="sensor_readings")
