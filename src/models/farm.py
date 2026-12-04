"""Farm and Crop ORM models."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Date, Enum as SAEnum, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin
from src.models.enums import CropSeason

if TYPE_CHECKING:
    from src.models.disease_scan import DiseaseScan
    from src.models.recommendation import Recommendation
    from src.models.sensor_reading import SensorReading
    from src.models.user import User


class Farm(TimestampMixin, Base):
    """Agricultural land parcel owned by a farmer."""

    __tablename__ = "farms"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    state: Mapped[str] = mapped_column(String(80), nullable=False)
    district: Mapped[str] = mapped_column(String(80), nullable=False)
    village: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    area_acres: Mapped[float] = mapped_column(Float, nullable=False)
    soil_type: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    owner: Mapped["User"] = relationship(back_populates="farms")
    crops: Mapped[List["Crop"]] = relationship(
        back_populates="farm",
        cascade="all, delete-orphan",
    )
    sensor_readings: Mapped[List["SensorReading"]] = relationship(
        back_populates="farm",
        cascade="all, delete-orphan",
    )
    disease_scans: Mapped[List["DiseaseScan"]] = relationship(back_populates="farm")
    recommendations: Mapped[List["Recommendation"]] = relationship(back_populates="farm")


class Crop(TimestampMixin, Base):
    """Specific crop planted on a farm during a cropping season."""

    __tablename__ = "crops"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    farm_id: Mapped[int] = mapped_column(
        ForeignKey("farms.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    crop_name: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    variety: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    season: Mapped[CropSeason] = mapped_column(
        SAEnum(CropSeason, name="crop_season", native_enum=False),
        default=CropSeason.KHARIF,
        nullable=False,
    )
    sowing_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    expected_harvest_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    area_acres: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="growing", nullable=False)

    farm: Mapped["Farm"] = relationship(back_populates="crops")
    disease_scans: Mapped[List["DiseaseScan"]] = relationship(back_populates="crop")
    recommendations: Mapped[List["Recommendation"]] = relationship(back_populates="crop")
