"""Transparent cultivation cost, revenue and scenario analysis (INR)."""
from __future__ import annotations
from pydantic import BaseModel, Field, ConfigDict

class CostBreakdown(BaseModel):
    model_config = ConfigDict(extra="forbid")
    seed: float = Field(default=0, ge=0)
    fertilizer: float = Field(default=0, ge=0)
    pesticide: float = Field(default=0, ge=0)
    irrigation: float = Field(default=0, ge=0)
    labour: float = Field(default=0, ge=0)
    machinery: float = Field(default=0, ge=0)
    transport: float = Field(default=0, ge=0)
    other: float = Field(default=0, ge=0)
    @property
    def total(self) -> float:
        return sum(self.model_dump().values())

class ProfitAnalysisInput(BaseModel):
    crop_name: str = Field(min_length=2, max_length=80)
    area_acres: float = Field(gt=0, le=10000)
    yield_quintals_per_acre: float = Field(gt=0, le=2000)
    price_per_quintal_inr: float = Field(gt=0)
    costs: CostBreakdown
    ai_assisted_cost_reduction_pct: float = Field(default=8, ge=0, le=100)
    ai_assisted_yield_gain_pct: float = Field(default=5, ge=0, le=500)

def _scenario(area: float, yield_per_acre: float, price: float, cost: float) -> dict:
    quantity = area * yield_per_acre
    revenue = quantity * price
    profit = revenue - cost
    return {"yield_quintals": round(quantity, 2), "revenue_inr": round(revenue, 2), "cost_inr": round(cost, 2), "profit_inr": round(profit, 2), "roi_pct": round(profit / cost * 100, 2) if cost else 0.0, "profit_margin_pct": round(profit / revenue * 100, 2) if revenue else 0.0, "break_even_price_inr": round(cost / quantity, 2) if quantity else 0.0}

def analyze_profit(payload: ProfitAnalysisInput) -> dict:
    baseline = _scenario(payload.area_acres, payload.yield_quintals_per_acre, payload.price_per_quintal_inr, payload.costs.total)
    assisted_cost = payload.costs.total * (1 - payload.ai_assisted_cost_reduction_pct / 100)
    assisted_yield = payload.yield_quintals_per_acre * (1 + payload.ai_assisted_yield_gain_pct / 100)
    assisted = _scenario(payload.area_acres, assisted_yield, payload.price_per_quintal_inr, assisted_cost)
    return {"crop_name": payload.crop_name, "area_acres": payload.area_acres, "traditional": baseline, "ai_assisted": assisted, "additional_profit_inr": round(assisted["profit_inr"] - baseline["profit_inr"], 2), "assumptions": ["AI-assisted changes are scenario assumptions, not guaranteed outcomes.", "All monetary values are in Indian rupees (INR)."]}
