"""Irrigation guidance API endpoint."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import APIResponse
from src.core.exceptions import NotFoundError
from src.database import get_db_session
from src.models import SensorReading

router = APIRouter(prefix="/irrigation", tags=["Irrigation Guidance"])


class IrrigationStatusResponse(BaseModel):
    """Irrigation urgency assessment and watering schedule guidance."""

    crop_name: str
    farm_id: Optional[int] = None
    soil_moisture_pct: float
    temperature_c: float
    rainfall_mm: float
    urgency: str
    irrigate_now: bool
    recommended_water_mm: float
    next_check_hours: int
    guidance: str


@router.get(
    "/status",
    response_model=APIResponse[IrrigationStatusResponse],
    summary="Get irrigation status and guidance",
    description=(
        "Evaluate irrigation need using provided moisture/weather parameters or the latest "
        "stored sensor reading for a farm_id."
    ),
)
async def get_irrigation_status(
    crop_name: str = Query(default="Wheat", min_length=2, max_length=80),
    farm_id: Optional[int] = Query(default=None, gt=0),
    soil_moisture: Optional[float] = Query(default=None, ge=0.0, le=100.0),
    temperature_c: Optional[float] = Query(default=None, ge=-10.0, le=55.0),
    rainfall_mm: float = Query(default=0.0, ge=0.0, le=500.0),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[IrrigationStatusResponse]:
    """Compute irrigation status from sensor readings or direct query values."""
    moisture = soil_moisture
    temp = temperature_c
    rain = rainfall_mm

    if farm_id is not None and (moisture is None or temp is None):
        latest_reading = await session.scalar(
            select(SensorReading)
            .where(SensorReading.farm_id == farm_id)
            .order_by(desc(SensorReading.recorded_at), desc(SensorReading.id))
            .limit(1)
        )
        if latest_reading is None and moisture is None:
            raise NotFoundError(
                f"No sensor readings found for farm_id={farm_id}.",
                details={"farm_id": farm_id},
            )
        if latest_reading is not None:
            if moisture is None and latest_reading.soil_moisture is not None:
                moisture = latest_reading.soil_moisture
            if temp is None and latest_reading.temperature_c is not None:
                temp = latest_reading.temperature_c
            if rainfall_mm == 0.0 and latest_reading.rainfall_mm is not None:
                rain = latest_reading.rainfall_mm

    effective_moisture = 40.0 if moisture is None else moisture
    effective_temp = 26.0 if temp is None else temp

    if rain >= 15.0:
        urgency = "low"
        irrigate_now = False
        water_mm = 0.0
        next_hours = 48
        guidance = "Recent rainfall is sufficient; hold irrigation and ensure field drainage."
    elif effective_moisture < 25.0 or (effective_moisture < 32.0 and effective_temp >= 34.0):
        urgency = "high"
        irrigate_now = True
        water_mm = 35.0
        next_hours = 12
        guidance = (
            f"Soil moisture ({effective_moisture:.1f}%) is critically low for {crop_name}. "
            "Schedule irrigation early morning or late evening."
        )
    elif effective_moisture < 40.0:
        urgency = "moderate"
        irrigate_now = True
        water_mm = 20.0
        next_hours = 24
        guidance = (
            f"Soil moisture ({effective_moisture:.1f}%) is approaching threshold. "
            "Plan light irrigation within 24 hours."
        )
    else:
        urgency = "optimal"
        irrigate_now = False
        water_mm = 0.0
        next_hours = 36
        guidance = f"Soil moisture ({effective_moisture:.1f}%) is adequate; no immediate irrigation required."

    result = IrrigationStatusResponse(
        crop_name=crop_name,
        farm_id=farm_id,
        soil_moisture_pct=round(effective_moisture, 2),
        temperature_c=round(effective_temp, 2),
        rainfall_mm=round(rain, 2),
        urgency=urgency,
        irrigate_now=irrigate_now,
        recommended_water_mm=water_mm,
        next_check_hours=next_hours,
        guidance=guidance,
    )
    return APIResponse(message="Irrigation status evaluated.", data=result)
