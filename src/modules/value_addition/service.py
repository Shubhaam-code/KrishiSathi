"""Explainable value addition, cost-benefit and market ranking logic."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import date
from statistics import mean

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import CropProductOption
from src.modules.market_intelligence.repository import MarketPriceRepository
from src.modules.value_addition.schemas import (
    CostAnalysisRequest,
    MarketOpportunityRead,
    ValueAdditionAnalysisRead,
    ValueAdditionRecommendationRequest,
)


@dataclass(frozen=True)
class MarketObservation:
    """Average of the latest same-day matching mandi observations."""

    modal_price: float
    market_date: date
    source: str
    mandi: str
    state: str
    district: str


async def list_product_options(
    session: AsyncSession, crop_name: str | None = None
) -> list[CropProductOption]:
    stmt = select(CropProductOption)
    if crop_name:
        stmt = stmt.where(CropProductOption.crop_name.ilike(crop_name.strip()))
    return list((await session.scalars(stmt.order_by(CropProductOption.crop_name, CropProductOption.product_name))).all())


async def get_product_option(
    session: AsyncSession, crop_name: str, product_name: str
) -> CropProductOption | None:
    return await session.scalar(
        select(CropProductOption).where(
            CropProductOption.crop_name.ilike(crop_name.strip()),
            CropProductOption.product_name.ilike(product_name.strip()),
        )
    )


async def _latest_market_price(
    session: AsyncSession,
    product_name: str,
    state: str | None,
    district: str | None,
) -> MarketObservation | None:
    records = await asyncio.to_thread(
        MarketPriceRepository().list_prices, product_name, district, state
    )
    if not records:
        return None
    latest_date = max(record.market_date for record in records)
    latest_records = [record for record in records if record.market_date == latest_date]
    representative = latest_records[0]
    return MarketObservation(
        modal_price=mean(record.modal_price for record in latest_records),
        market_date=latest_date,
        source=", ".join(sorted({record.source for record in latest_records})),
        mandi=", ".join(sorted({record.mandi for record in latest_records})),
        state=", ".join(sorted({record.state for record in latest_records})),
        district=", ".join(sorted({record.district for record in latest_records})),
    )


async def _analyze_option(
    session: AsyncSession,
    option: CropProductOption,
    *,
    quantity_quintals: float,
    raw_crop_price_per_quintal_inr: float,
    sale_price_per_quintal_inr: float | None = None,
    processing_cost_per_quintal_inr: float | None = None,
    equipment_cost_inr: float | None = None,
    state: str | None = None,
    district: str | None = None,
) -> ValueAdditionAnalysisRead:
    market = await _latest_market_price(session, option.product_name, state, district)
    if sale_price_per_quintal_inr is not None:
        market_source = "user_input"
        effective_sale_price = sale_price_per_quintal_inr
    elif market:
        market_source = "market_observation"
        effective_sale_price = market.modal_price
    else:
        market_source = "indicative_estimate"
        effective_sale_price = option.indicative_price_per_quintal_inr
    unit_processing_cost = (
        processing_cost_per_quintal_inr
        if processing_cost_per_quintal_inr is not None
        else option.processing_cost_per_quintal_inr
    )
    equipment_cost = equipment_cost_inr if equipment_cost_inr is not None else option.equipment_cost_inr
    output_quantity = quantity_quintals * option.output_yield_pct / 100
    raw_value = quantity_quintals * raw_crop_price_per_quintal_inr
    processing_cost = quantity_quintals * unit_processing_cost
    total_investment = raw_value + processing_cost + equipment_cost
    revenue = output_quantity * effective_sale_price
    additional_profit = revenue - raw_value - processing_cost - equipment_cost
    roi = additional_profit / total_investment * 100 if total_investment else 0.0
    break_even_price = total_investment / output_quantity if output_quantity else 0.0

    reasons = [
        f"Estimated processed output is {option.output_yield_pct:g}% of raw quantity.",
        "Uses the latest matching mandi observation." if market else "Uses an indicative planning price because no matching mandi observation is available.",
    ]
    if additional_profit > 0:
        reasons.append("Estimated proceeds exceed raw crop value and processing investment.")
    else:
        reasons.append("Estimated proceeds do not cover the raw crop value and processing investment.")

    return ValueAdditionAnalysisRead(
        crop_name=option.crop_name,
        product_name=option.product_name,
        processing_method=option.processing_method,
        quantity_quintals=round(quantity_quintals, 2),
        output_quintals=round(output_quantity, 2),
        raw_crop_value_inr=round(raw_value, 2),
        processing_cost_inr=round(processing_cost, 2),
        equipment_cost_inr=round(equipment_cost, 2),
        total_investment_inr=round(total_investment, 2),
        expected_revenue_inr=round(revenue, 2),
        additional_profit_vs_raw_sale_inr=round(additional_profit, 2),
        return_on_investment_pct=round(roi, 2),
        break_even_product_price_per_quintal_inr=round(break_even_price, 2),
        product_market_price_per_quintal_inr=round(effective_sale_price, 2),
        market_price_source=market_source,
        market_price_date=market.market_date if market and market_source == "market_observation" else None,
        market_opportunity=option.market_opportunity,
        estimate_basis=option.estimate_basis,
        recommendation_reasons=reasons,
    )


async def analyze_product(
    session: AsyncSession,
    option: CropProductOption,
    payload: CostAnalysisRequest,
) -> ValueAdditionAnalysisRead:
    return await _analyze_option(
        session,
        option,
        quantity_quintals=payload.quantity_quintals,
        raw_crop_price_per_quintal_inr=payload.raw_crop_price_per_quintal_inr,
        sale_price_per_quintal_inr=payload.sale_price_per_quintal_inr,
        processing_cost_per_quintal_inr=payload.processing_cost_per_quintal_inr,
        equipment_cost_inr=payload.equipment_cost_inr,
        state=payload.state,
        district=payload.district,
    )


async def recommend_value_addition(
    session: AsyncSession, payload: ValueAdditionRecommendationRequest
) -> list[ValueAdditionAnalysisRead]:
    options = await list_product_options(session, payload.crop_name)
    analyses = [
        await _analyze_option(
            session,
            option,
            quantity_quintals=payload.quantity_quintals,
            raw_crop_price_per_quintal_inr=payload.raw_crop_price_per_quintal_inr,
            state=payload.state,
            district=payload.district,
        )
        for option in options
    ]
    # Transparent deterministic ranking: expected incremental INR return first,
    # then ROI, with product name as a stable tie-breaker.
    analyses.sort(
        key=lambda item: (
            -item.additional_profit_vs_raw_sale_inr,
            -item.return_on_investment_pct,
            item.product_name.casefold(),
        )
    )
    for index, item in enumerate(analyses):
        item.rank = index + 1
    return analyses


async def list_market_opportunities(
    session: AsyncSession,
    crop_name: str,
    state: str | None = None,
    district: str | None = None,
) -> list[MarketOpportunityRead]:
    opportunities = []
    for option in await list_product_options(session, crop_name):
        market = await _latest_market_price(session, option.product_name, state, district)
        opportunities.append(
            MarketOpportunityRead(
                crop_name=option.crop_name,
                product_name=option.product_name,
                processing_method=option.processing_method,
                market_opportunity=option.market_opportunity,
                indicative_price_per_quintal_inr=option.indicative_price_per_quintal_inr,
                observed_price_per_quintal_inr=(market.modal_price if market else None),
                observed_price_date=(market.market_date if market else None),
                observed_price_source=(market.source if market else "no_observation"),
                observation_mandi=(market.mandi if market else None),
                observed_state=(market.state if market else None),
                observed_district=(market.district if market else None),
                estimate_basis=option.estimate_basis,
            )
        )
    return opportunities
