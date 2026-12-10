"""Request and response schemas for buyer profiles and matches."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class BuyerRequirementInput(BaseModel):
    crop_name: str = Field(..., min_length=1, max_length=100)
    variety: Optional[str] = Field(default=None, max_length=100)
    min_quantity_quintals: float = Field(default=1.0, gt=0.0)
    max_quantity_quintals: float = Field(..., gt=0.0)
    min_price_per_quintal: Optional[float] = Field(default=None, ge=0.0)

    @model_validator(mode="after")
    def check_quantity_range(self) -> "BuyerRequirementInput":
        if self.min_quantity_quintals > self.max_quantity_quintals:
            raise ValueError("minimum quantity cannot exceed maximum quantity")
        return self


class BuyerProfileCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    state: str = Field(..., min_length=1, max_length=80)
    district: str = Field(..., min_length=1, max_length=80)
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    max_distance_km: float = Field(default=100.0, gt=0.0, le=2000.0)
    requirements: List[BuyerRequirementInput] = Field(..., min_length=1, max_length=50)

    @model_validator(mode="after")
    def require_coordinate_pair(self) -> "BuyerProfileCreate":
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("latitude and longitude must be provided together")
        return self


class BuyerRequirementRead(BuyerRequirementInput):
    id: int


class BuyerProfileRead(BaseModel):
    id: int
    buyer_user_id: int
    buyer_name: str
    contact_phone: Optional[str]
    state: str
    district: str
    latitude: Optional[float]
    longitude: Optional[float]
    max_distance_km: float
    requirements: List[BuyerRequirementRead]


class BuyerRecommendationRequest(BaseModel):
    crop_name: str = Field(..., min_length=1, max_length=100)
    variety: Optional[str] = Field(default=None, max_length=100)
    quantity_quintals: float = Field(..., gt=0.0)
    state: str = Field(..., min_length=1, max_length=80)
    district: str = Field(..., min_length=1, max_length=80)
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    limit: int = Field(default=20, ge=1, le=100)

    @model_validator(mode="after")
    def require_coordinate_pair(self) -> "BuyerRecommendationRequest":
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("latitude and longitude must be provided together")
        return self


class BuyerRecommendationRead(BaseModel):
    buyer_user_id: int
    buyer_name: str
    contact_phone: Optional[str]
    crop_name: str
    matched_variety: Optional[str]
    min_quantity_quintals: float
    max_quantity_quintals: float
    min_price_per_quintal: Optional[float]
    state: str
    district: str
    distance_km: Optional[float]
    match_score: float
    match_reasons: List[str]
