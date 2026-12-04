"""Pydantic v2 schemas for ORM entities."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from src.models.enums import CropSeason, ListingStatus, RecommendationCategory, UserRole


class ORMBaseSchema(BaseModel):
    """Base schema supporting SQLAlchemy ORM attribute loading."""

    model_config = ConfigDict(from_attributes=True)


# --- User ---
class UserCreate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    phone: Optional[str] = Field(default=None, max_length=20)
    password: str = Field(..., min_length=8, max_length=128)
    role: UserRole = UserRole.FARMER
    state: Optional[str] = Field(default=None, max_length=80)
    district: Optional[str] = Field(default=None, max_length=80)
    preferred_language: str = Field(default="en", pattern="^(en|hi)$")


class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    phone: Optional[str] = Field(default=None, max_length=20)
    state: Optional[str] = Field(default=None, max_length=80)
    district: Optional[str] = Field(default=None, max_length=80)
    preferred_language: Optional[str] = Field(default=None, pattern="^(en|hi)$")
    is_active: Optional[bool] = None


class UserRead(ORMBaseSchema):
    id: int
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    role: UserRole
    state: Optional[str] = None
    district: Optional[str] = None
    preferred_language: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


# --- Farm & Crop ---
class FarmCreate(BaseModel):
    owner_id: int = Field(..., gt=0)
    name: str = Field(..., min_length=1, max_length=120)
    state: str = Field(..., min_length=1, max_length=80)
    district: str = Field(..., min_length=1, max_length=80)
    village: Optional[str] = Field(default=None, max_length=120)
    area_acres: float = Field(..., gt=0.0)
    soil_type: Optional[str] = Field(default=None, max_length=60)
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)


class FarmRead(ORMBaseSchema):
    id: int
    owner_id: int
    name: str
    state: str
    district: str
    village: Optional[str] = None
    area_acres: float
    soil_type: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    created_at: datetime
    updated_at: datetime


class CropCreate(BaseModel):
    farm_id: int = Field(..., gt=0)
    crop_name: str = Field(..., min_length=1, max_length=100)
    variety: Optional[str] = Field(default=None, max_length=100)
    season: CropSeason = CropSeason.KHARIF
    sowing_date: Optional[date] = None
    expected_harvest_date: Optional[date] = None
    area_acres: float = Field(..., gt=0.0)
    status: str = Field(default="growing", max_length=40)


class CropRead(ORMBaseSchema):
    id: int
    farm_id: int
    crop_name: str
    variety: Optional[str] = None
    season: CropSeason
    sowing_date: Optional[date] = None
    expected_harvest_date: Optional[date] = None
    area_acres: float
    status: str
    created_at: datetime
    updated_at: datetime


# --- Disease Scan ---
class DiseaseScanCreate(BaseModel):
    user_id: int = Field(..., gt=0)
    farm_id: Optional[int] = Field(default=None, gt=0)
    crop_id: Optional[int] = Field(default=None, gt=0)
    image_path: str = Field(..., min_length=1, max_length=500)
    predicted_class: str = Field(..., min_length=1, max_length=120)
    confidence: float = Field(..., ge=0.0, le=1.0)
    is_uncertain: bool = False
    top_k_predictions: Optional[List[Dict[str, Any]]] = None
    advisory_payload: Optional[Dict[str, Any]] = None
    language: str = Field(default="en", pattern="^(en|hi)$")


class DiseaseScanRead(ORMBaseSchema):
    id: int
    user_id: int
    farm_id: Optional[int] = None
    crop_id: Optional[int] = None
    image_path: str
    predicted_class: str
    confidence: float
    is_uncertain: bool
    top_k_predictions: Optional[List[Dict[str, Any]]] = None
    advisory_payload: Optional[Dict[str, Any]] = None
    language: str
    created_at: datetime
    updated_at: datetime


# --- Sensor Reading ---
class SensorReadingCreate(BaseModel):
    farm_id: int = Field(..., gt=0)
    sensor_id: str = Field(..., min_length=1, max_length=80)
    soil_moisture: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    soil_ph: Optional[float] = Field(default=None, ge=0.0, le=14.0)
    temperature_c: Optional[float] = Field(default=None, ge=-50.0, le=70.0)
    humidity_pct: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    nitrogen_ppm: Optional[float] = Field(default=None, ge=0.0)
    phosphorus_ppm: Optional[float] = Field(default=None, ge=0.0)
    potassium_ppm: Optional[float] = Field(default=None, ge=0.0)
    rainfall_mm: Optional[float] = Field(default=None, ge=0.0)


class SensorReadingRead(ORMBaseSchema):
    id: int
    farm_id: int
    sensor_id: str
    soil_moisture: Optional[float] = None
    soil_ph: Optional[float] = None
    temperature_c: Optional[float] = None
    humidity_pct: Optional[float] = None
    nitrogen_ppm: Optional[float] = None
    phosphorus_ppm: Optional[float] = None
    potassium_ppm: Optional[float] = None
    rainfall_mm: Optional[float] = None
    recorded_at: datetime
    created_at: datetime


# --- Recommendation ---
class RecommendationCreate(BaseModel):
    user_id: int = Field(..., gt=0)
    farm_id: Optional[int] = Field(default=None, gt=0)
    crop_id: Optional[int] = Field(default=None, gt=0)
    category: RecommendationCategory
    title: str = Field(..., min_length=2, max_length=200)
    summary: str = Field(..., min_length=2)
    details_json: Optional[Dict[str, Any]] = None
    confidence_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    language: str = Field(default="en", pattern="^(en|hi)$")


class RecommendationRead(ORMBaseSchema):
    id: int
    user_id: int
    farm_id: Optional[int] = None
    crop_id: Optional[int] = None
    category: RecommendationCategory
    title: str
    summary: str
    details_json: Optional[Dict[str, Any]] = None
    confidence_score: Optional[float] = None
    language: str
    created_at: datetime
    updated_at: datetime


# --- Market Price & Group Listing ---
class MarketPriceCreate(BaseModel):
    crop_name: str = Field(..., min_length=1, max_length=100)
    variety: Optional[str] = Field(default=None, max_length=100)
    state: str = Field(..., min_length=1, max_length=80)
    district: str = Field(..., min_length=1, max_length=80)
    mandi_name: str = Field(..., min_length=1, max_length=120)
    min_price_per_quintal: float = Field(..., ge=0.0)
    max_price_per_quintal: float = Field(..., ge=0.0)
    modal_price_per_quintal: float = Field(..., ge=0.0)
    unit: str = Field(default="INR/quintal", max_length=30)
    price_date: date
    source: str = Field(default="AGMARKNET", max_length=80)


class MarketPriceRead(ORMBaseSchema):
    id: int
    crop_name: str
    variety: Optional[str] = None
    state: str
    district: str
    mandi_name: str
    min_price_per_quintal: float
    max_price_per_quintal: float
    modal_price_per_quintal: float
    unit: str
    price_date: date
    source: str
    created_at: datetime


class GroupListingCreate(BaseModel):
    creator_id: int = Field(..., gt=0)
    crop_name: str = Field(..., min_length=1, max_length=100)
    variety: Optional[str] = Field(default=None, max_length=100)
    quantity_quintals: float = Field(..., gt=0.0)
    target_price_per_quintal: float = Field(..., gt=0.0)
    min_contribution_quintals: float = Field(default=1.0, gt=0.0)
    state: str = Field(..., min_length=1, max_length=80)
    district: str = Field(..., min_length=1, max_length=80)
    status: ListingStatus = ListingStatus.OPEN
    expires_at: Optional[datetime] = None
    description: Optional[str] = None


class GroupListingRead(ORMBaseSchema):
    id: int
    creator_id: int
    crop_name: str
    variety: Optional[str] = None
    quantity_quintals: float
    target_price_per_quintal: float
    min_contribution_quintals: float
    state: str
    district: str
    status: ListingStatus
    expires_at: Optional[datetime] = None
    description: Optional[str] = None
    created_at: datetime
    updated_at: datetime
