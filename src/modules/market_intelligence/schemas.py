"""Validated request and response schemas for mandi price intelligence."""

from __future__ import annotations

from datetime import date as Date, datetime
from typing import Literal

from pydantic import AliasChoices, BaseModel, Field, computed_field, model_validator


class MarketPriceCreate(BaseModel):
    crop: str = Field(min_length=1, max_length=100)
    mandi: str = Field(min_length=1, max_length=120)
    district: str = Field(min_length=1, max_length=120)
    state: str = Field(min_length=1, max_length=120)
    date: Date = Field(validation_alias=AliasChoices("market_date", "date"))
    min_price: float | None = Field(default=None, ge=0)
    max_price: float | None = Field(default=None, ge=0)
    modal_price: float = Field(ge=0)
    unit: str = Field(default="INR/quintal", max_length=32)
    source: str = Field(default="manual", max_length=80)

    @model_validator(mode="after")
    def validate_price_range(self) -> MarketPriceCreate:
        if self.source.casefold() != "agmarknet" and (self.min_price is None or self.max_price is None):
            raise ValueError("min_price and max_price are required for manual price records")
        if self.min_price is not None and self.max_price is not None:
            if self.min_price > self.max_price:
                raise ValueError("min_price must not exceed max_price")
            if not self.min_price <= self.modal_price <= self.max_price:
                raise ValueError("modal_price must be between min_price and max_price")
        return self

    @computed_field
    @property
    def market_date(self) -> Date:
        """Expose the explicit mandi date while retaining the legacy date field."""
        return self.date


class MarketPriceRecord(MarketPriceCreate):
    id: int
    imported_at: datetime


class MarketPriceSearchRequest(BaseModel):
    crop: str = Field(min_length=1, max_length=100)
    state: str = Field(min_length=1, max_length=120)
    district: str | None = Field(default=None, max_length=120)
    market_date: Date | None = None


class MarketPriceSearchResponse(BaseModel):
    crop: str
    state: str
    district: str | None
    market_date: Date | None
    imported_at: datetime | None
    status: Literal["fresh", "cached", "stale", "no_data"]
    stale: bool
    message: str
    records: list[MarketPriceRecord]


class MandiComparison(BaseModel):
    mandi: str
    latest_date: Date
    latest_modal_price: float
    unit: str


class DailyPriceTrend(BaseModel):
    date: Date
    average_modal_price: float
    observations: int


class MarketPriceAnalysis(BaseModel):
    crop: str
    count: int
    unit: str
    comparison: list[MandiComparison]
    trend: list[DailyPriceTrend]
    records: list[MarketPriceRecord]
