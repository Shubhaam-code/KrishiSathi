"""Crop yield prediction API endpoint."""

from __future__ import annotations

from typing import List

from fastapi import APIRouter
from pydantic import BaseModel, Field

from src.api.schemas import APIResponse
from src.models.enums import CropSeason

router = APIRouter(prefix="/yield", tags=["Yield Prediction"])

CROP_BASELINE_QUINTALS_PER_ACRE = {
    "wheat": 18.5,
    "rice": 21.0,
    "maize": 20.0,
    "corn": 20.0,
    "cotton": 8.5,
    "soybean": 9.5,
    "potato": 95.0,
    "tomato": 110.0,
    "sugarcane": 320.0,
}


class YieldPredictRequest(BaseModel):
    """Input parameters for crop yield estimation."""

    crop_name: str = Field(..., min_length=2, max_length=80)
    area_acres: float = Field(..., gt=0.0, le=10000.0)
    season: CropSeason = CropSeason.KHARIF
    soil_type: str = Field(default="Alluvial_Soil", min_length=2, max_length=60)
    rainfall_mm: float = Field(default=650.0, ge=0.0, le=5000.0)
    temperature_c: float = Field(default=26.0, ge=-10.0, le=55.0)
    nitrogen_ppm: float = Field(default=100.0, ge=0.0, le=1000.0)
    phosphorus_ppm: float = Field(default=45.0, ge=0.0, le=1000.0)
    potassium_ppm: float = Field(default=150.0, ge=0.0, le=1000.0)
    irrigation_available: bool = True


class YieldPredictResponse(BaseModel):
    """Estimated crop yield output."""

    crop_name: str
    area_acres: float
    predicted_yield_quintals_per_acre: float
    total_predicted_quintals: float
    confidence_interval_quintals: List[float]
    limiting_factors: List[str]
    model_type: str = "agronomic_baseline_estimator"


@router.post(
    "/predict",
    response_model=APIResponse[YieldPredictResponse],
    summary="Predict crop yield",
    description="Estimate crop yield per acre and total harvest volume from farm and weather inputs.",
)
async def predict_yield(payload: YieldPredictRequest) -> APIResponse[YieldPredictResponse]:
    """Compute baseline agronomic yield forecast."""
    base_yield = CROP_BASELINE_QUINTALS_PER_ACRE.get(payload.crop_name.strip().lower(), 14.0)
    factor = 1.0
    limiting_factors: List[str] = []

    if not payload.irrigation_available and payload.rainfall_mm < 450.0:
        factor *= 0.80
        limiting_factors.append("Low rainfall without supplemental irrigation")

    if payload.nitrogen_ppm < 60.0:
        factor *= 0.88
        limiting_factors.append("Low soil nitrogen levels")

    if payload.phosphorus_ppm < 25.0:
        factor *= 0.92
        limiting_factors.append("Low soil phosphorus levels")

    if payload.temperature_c > 38.0 or payload.temperature_c < 10.0:
        factor *= 0.85
        limiting_factors.append("Sub-optimal ambient temperature")

    if payload.irrigation_available and 70.0 <= payload.nitrogen_ppm <= 220.0:
        factor *= 1.06

    per_acre = round(base_yield * factor, 2)
    total_quintals = round(per_acre * payload.area_acres, 2)
    margin = round(total_quintals * 0.12, 2)

    result = YieldPredictResponse(
        crop_name=payload.crop_name,
        area_acres=payload.area_acres,
        predicted_yield_quintals_per_acre=per_acre,
        total_predicted_quintals=total_quintals,
        confidence_interval_quintals=[
            round(max(0.0, total_quintals - margin), 2),
            round(total_quintals + margin, 2),
        ],
        limiting_factors=limiting_factors,
    )
    return APIResponse(message="Yield prediction generated.", data=result)
