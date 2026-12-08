"""Pydantic schemas and range checks for incoming agronomic data."""
from __future__ import annotations
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

class SoilDataInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ph: float = Field(ge=0, le=14)
    nitrogen_ppm: float = Field(ge=0, le=1000)
    phosphorus_ppm: float = Field(ge=0, le=1000)
    potassium_ppm: float = Field(ge=0, le=1000)
    moisture_pct: float = Field(ge=0, le=100)

class WeatherDataInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    temperature_c: float = Field(ge=-80, le=65)
    humidity_pct: float = Field(ge=0, le=100)
    rainfall_mm: float = Field(ge=0, le=1000)
    wind_speed_kph: float = Field(ge=0, le=400)
    observed_at: datetime

    @field_validator("observed_at")
    @classmethod
    def timestamp_not_future(cls, value: datetime) -> datetime:
        now = datetime.now(value.tzinfo) if value.tzinfo else datetime.now()
        if value > now:
            raise ValueError("observed_at cannot be in the future")
        return value

class CropObservationInput(BaseModel):
    crop_name: str = Field(min_length=2, max_length=80)
    area_acres: float = Field(gt=0, le=10000)
    soil: SoilDataInput
    weather: WeatherDataInput

class ImageQualityResult(BaseModel):
    valid: bool
    width: int
    height: int
    format: str | None = None
    blur_score: float | None = None
    brightness: float | None = None
    warnings: list[str] = Field(default_factory=list)
