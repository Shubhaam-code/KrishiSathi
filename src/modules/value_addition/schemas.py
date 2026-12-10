"""Request and response schemas for crop processing recommendations."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CropProductOptionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    crop_name: str
    product_name: str
    processing_method: str
    method_description: str
    output_yield_pct: float
    processing_cost_per_quintal_inr: float
    equipment_cost_inr: float
    indicative_price_per_quintal_inr: float
    market_opportunity: str
    estimate_basis: str | None


class ValueAdditionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

    crop_name: str = Field(min_length=2, max_length=100)
    quantity_quintals: float = Field(gt=0, le=100000)
    raw_crop_price_per_quintal_inr: float = Field(gt=0, le=10_000_000)
    state: str | None = Field(default=None, min_length=1, max_length=80)
    district: str | None = Field(default=None, min_length=1, max_length=80)

    @field_validator("crop_name", "state", "district")
    @classmethod
    def clean_location_and_crop(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("value must not be blank")
        return cleaned


class CostAnalysisRequest(ValueAdditionRequest):
    product_name: str = Field(min_length=2, max_length=120)
    sale_price_per_quintal_inr: float = Field(gt=0, le=10_000_000)
    processing_cost_per_quintal_inr: float | None = Field(default=None, ge=0, le=10_000_000)
    equipment_cost_inr: float | None = Field(default=None, ge=0, le=1_000_000_000_000)

    @field_validator("product_name")
    @classmethod
    def clean_product_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("product_name must not be blank")
        return cleaned


class ValueAdditionAnalysisRead(BaseModel):
    crop_name: str
    product_name: str
    processing_method: str
    quantity_quintals: float
    output_quintals: float
    raw_crop_value_inr: float
    processing_cost_inr: float
    equipment_cost_inr: float
    total_investment_inr: float
    expected_revenue_inr: float
    additional_profit_vs_raw_sale_inr: float
    return_on_investment_pct: float
    break_even_product_price_per_quintal_inr: float
    product_market_price_per_quintal_inr: float
    market_price_source: str
    market_price_date: date | None
    market_opportunity: str
    estimate_basis: str | None
    rank: int | None = None
    recommendation_reasons: list[str] = Field(default_factory=list)


class ValueAdditionRecommendationRequest(ValueAdditionRequest):
    pass


class MarketOpportunityRead(BaseModel):
    crop_name: str
    product_name: str
    processing_method: str
    market_opportunity: str
    indicative_price_per_quintal_inr: float
    observed_price_per_quintal_inr: float | None
    observed_price_date: date | None
    observed_price_source: str
    observation_mandi: str | None
    observed_state: str | None
    observed_district: str | None
    estimate_basis: str | None
