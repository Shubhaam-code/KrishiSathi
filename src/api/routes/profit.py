"""Profit estimation API endpoint."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel, Field

from src.api.schemas import APIResponse

router = APIRouter(prefix="/profit", tags=["Profit Estimation"])


class ProfitEstimateRequest(BaseModel):
    """Input cost and revenue parameters for crop profit estimation."""

    crop_name: str = Field(..., min_length=2, max_length=80)
    area_acres: float = Field(..., gt=0.0, le=10000.0)
    expected_yield_quintals_per_acre: float = Field(..., gt=0.0, le=2000.0)
    market_price_per_quintal: float = Field(..., gt=0.0)
    seed_cost: float = Field(default=0.0, ge=0.0)
    fertilizer_cost: float = Field(default=0.0, ge=0.0)
    irrigation_cost: float = Field(default=0.0, ge=0.0)
    labor_cost: float = Field(default=0.0, ge=0.0)
    other_cost: float = Field(default=0.0, ge=0.0)


class ProfitEstimateResponse(BaseModel):
    """Detailed farm revenue, cost, net profit, and break-even metrics."""

    crop_name: str
    area_acres: float
    total_expected_quintals: float
    gross_revenue_inr: float
    total_cost_inr: float
    net_profit_inr: float
    profit_per_acre_inr: float
    profit_margin_pct: float
    roi_pct: float
    breakeven_price_per_quintal_inr: float


@router.post(
    "/estimate",
    response_model=APIResponse[ProfitEstimateResponse],
    summary="Estimate crop profit and ROI",
    description="Calculate expected revenue, input costs, net profit, ROI, and break-even price.",
)
async def estimate_profit(
    payload: ProfitEstimateRequest,
) -> APIResponse[ProfitEstimateResponse]:
    """Compute farm profitability breakdown from expected yield, price, and input costs."""
    total_quintals = payload.area_acres * payload.expected_yield_quintals_per_acre
    gross_revenue = total_quintals * payload.market_price_per_quintal
    total_cost = (
        payload.seed_cost
        + payload.fertilizer_cost
        + payload.irrigation_cost
        + payload.labor_cost
        + payload.other_cost
    )
    net_profit = gross_revenue - total_cost
    profit_per_acre = net_profit / payload.area_acres
    profit_margin_pct = (net_profit / gross_revenue * 100.0) if gross_revenue > 0 else 0.0
    roi_pct = (net_profit / total_cost * 100.0) if total_cost > 0 else 0.0
    breakeven_price = (total_cost / total_quintals) if total_quintals > 0 else 0.0

    result = ProfitEstimateResponse(
        crop_name=payload.crop_name,
        area_acres=payload.area_acres,
        total_expected_quintals=round(total_quintals, 2),
        gross_revenue_inr=round(gross_revenue, 2),
        total_cost_inr=round(total_cost, 2),
        net_profit_inr=round(net_profit, 2),
        profit_per_acre_inr=round(profit_per_acre, 2),
        profit_margin_pct=round(profit_margin_pct, 2),
        roi_pct=round(roi_pct, 2),
        breakeven_price_per_quintal_inr=round(breakeven_price, 2),
    )
    return APIResponse(message="Profit estimation computed.", data=result)

# Scenario comparison endpoint is implemented by the analytics module (Issue #12).
from src.modules.profit_analysis import ProfitAnalysisInput, analyze_profit

@router.post(
    "/compare",
    summary="Compare traditional and AI-assisted cultivation economics",
    description="Compare revenue, costs, net profit, ROI and break-even price under explicit scenario assumptions.",
)
async def compare_profit(payload: ProfitAnalysisInput) -> APIResponse[dict]:
    result = analyze_profit(payload)
    return APIResponse(message="Profit scenarios compared.", data=result)
