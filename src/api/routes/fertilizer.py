"""Fertilizer recommendation API endpoint."""

from __future__ import annotations

from typing import Dict, List

from fastapi import APIRouter
from pydantic import BaseModel, Field

from src.api.schemas import APIResponse

router = APIRouter(prefix="/fertilizer", tags=["Fertilizer Advice"])

CROP_NPK_TARGETS_PPM: Dict[str, tuple[float, float, float]] = {
    "wheat": (120.0, 60.0, 140.0),
    "rice": (130.0, 55.0, 140.0),
    "maize": (140.0, 65.0, 150.0),
    "cotton": (110.0, 50.0, 160.0),
    "potato": (150.0, 75.0, 180.0),
    "tomato": (135.0, 70.0, 175.0),
}


class FertilizerRecommendRequest(BaseModel):
    """Input soil nutrient profile for fertilizer planning."""

    crop_name: str = Field(..., min_length=2, max_length=80)
    area_acres: float = Field(default=1.0, gt=0.0, le=10000.0)
    soil_type: str = Field(default="Alluvial_Soil", min_length=2, max_length=60)
    soil_ph: float = Field(default=6.8, ge=0.0, le=14.0)
    nitrogen_ppm: float = Field(..., ge=0.0, le=1000.0)
    phosphorus_ppm: float = Field(..., ge=0.0, le=1000.0)
    potassium_ppm: float = Field(..., ge=0.0, le=1000.0)
    language: str = Field(default="en", pattern="^(en|hi)$")


class FertilizerDosage(BaseModel):
    """Recommended fertilizer product dosage."""

    product: str
    kg_per_acre: float
    total_kg: float


class FertilizerRecommendResponse(BaseModel):
    """Fertilizer and soil amendment recommendation."""

    crop_name: str
    soil_status: str
    ph_guidance: str
    dosages: List[FertilizerDosage]
    notes: List[str]
    language: str


@router.post(
    "/recommend",
    response_model=APIResponse[FertilizerRecommendResponse],
    summary="Recommend fertilizer plan",
    description="Compute NPK deficits and recommend Urea, DAP, and MOP dosages in English or Hindi.",
)
async def recommend_fertilizer(
    payload: FertilizerRecommendRequest,
) -> APIResponse[FertilizerRecommendResponse]:
    """Generate NPK fertilizer and pH correction guidance."""
    target_n, target_p, target_k = CROP_NPK_TARGETS_PPM.get(
        payload.crop_name.strip().lower(), (120.0, 60.0, 140.0)
    )

    n_deficit = max(0.0, target_n - payload.nitrogen_ppm)
    p_deficit = max(0.0, target_p - payload.phosphorus_ppm)
    k_deficit = max(0.0, target_k - payload.potassium_ppm)

    # Approximate conversion from ppm deficit to standard fertilizer kg/acre
    dap_kg_acre = round(p_deficit * 0.75, 1)
    n_supplied_by_dap = dap_kg_acre * 0.18
    remaining_n_kg = max(0.0, (n_deficit * 0.45) - n_supplied_by_dap)
    urea_kg_acre = round(remaining_n_kg / 0.46, 1) if remaining_n_kg > 0 else 0.0
    mop_kg_acre = round((k_deficit * 0.35) / 0.60, 1) if k_deficit > 0 else 0.0

    dosages = [
        FertilizerDosage(
            product="Urea (46% N)",
            kg_per_acre=urea_kg_acre,
            total_kg=round(urea_kg_acre * payload.area_acres, 1),
        ),
        FertilizerDosage(
            product="DAP (18-46-0)",
            kg_per_acre=dap_kg_acre,
            total_kg=round(dap_kg_acre * payload.area_acres, 1),
        ),
        FertilizerDosage(
            product="MOP (60% K2O)",
            kg_per_acre=mop_kg_acre,
            total_kg=round(mop_kg_acre * payload.area_acres, 1),
        ),
    ]

    is_hi = payload.language == "hi"
    if payload.soil_ph < 5.8:
        ph_guidance = (
            "मिट्टी अम्लीय है — बुवाई से पहले कृषि चूना मिलाएं।"
            if is_hi
            else "Soil is acidic — apply agricultural lime before sowing."
        )
    elif payload.soil_ph > 8.2:
        ph_guidance = (
            "मिट्टी क्षारीय है — जिप्सम और जैविक खाद का उपयोग करें।"
            if is_hi
            else "Soil is alkaline — incorporate gypsum and organic compost."
        )
    else:
        ph_guidance = (
            "मिट्टी का pH स्तर फसल के लिए उपयुक्त है।"
            if is_hi
            else "Soil pH is within the optimal range for nutrient uptake."
        )

    deficits_present = any(d.kg_per_acre > 0 for d in dosages)
    soil_status = (
        ("पोषक तत्वों की कमी पाई गई" if is_hi else "Nutrient supplementation recommended")
        if deficits_present
        else ("पोषक तत्व संतुलित हैं" if is_hi else "NPK levels are balanced")
    )
    notes = (
        [
            "नाइट्रोजन (यूरिया) को 2–3 बार में बांटकर दें।",
            "रासायनिक खाद के साथ गोबर की सड़ी खाद या वर्मीकम्पोस्ट मिलाकर प्रयोग करें।",
        ]
        if is_hi
        else [
            "Apply nitrogen (Urea) in 2–3 split doses rather than all at once.",
            "Pair chemical fertilizers with well-decomposed farmyard manure or compost.",
        ]
    )

    result = FertilizerRecommendResponse(
        crop_name=payload.crop_name,
        soil_status=soil_status,
        ph_guidance=ph_guidance,
        dosages=dosages,
        notes=notes,
        language=payload.language,
    )
    return APIResponse(message="Fertilizer recommendation generated.", data=result)
