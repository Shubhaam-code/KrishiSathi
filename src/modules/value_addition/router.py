"""Authenticated endpoints for crop processing options and economics."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import APIResponse
from src.auth.dependencies import require_roles
from src.auth.schemas import UserRole as AuthUserRole
from src.database import get_db_session
from src.modules.value_addition.schemas import (
    CostAnalysisRequest,
    CropProductOptionRead,
    MarketOpportunityRead,
    ValueAdditionAnalysisRead,
    ValueAdditionRecommendationRequest,
)
from src.modules.value_addition.service import (
    analyze_product,
    get_product_option,
    list_market_opportunities,
    list_product_options,
    recommend_value_addition,
)


router = APIRouter(prefix="/value-addition", tags=["Value Addition"])
_farmer = Depends(require_roles(AuthUserRole.FARMER))


@router.get(
    "/products",
    response_model=APIResponse[list[CropProductOptionRead]],
    summary="List documented crop processing options",
)
async def read_products(
    crop_name: str | None = Query(default=None, min_length=2, max_length=100),
    _current_user=_farmer,
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[list[CropProductOptionRead]]:
    options = await list_product_options(session, crop_name)
    return APIResponse(
        message=f"Found {len(options)} value addition option(s).",
        data=[CropProductOptionRead.model_validate(option) for option in options],
    )


@router.get(
    "/opportunities",
    response_model=APIResponse[list[MarketOpportunityRead]],
    summary="Compare processing options with observed mandi prices",
)
async def read_opportunities(
    crop_name: str = Query(min_length=2, max_length=100),
    state: str | None = Query(default=None, min_length=1, max_length=80),
    district: str | None = Query(default=None, min_length=1, max_length=80),
    _current_user=_farmer,
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[list[MarketOpportunityRead]]:
    results = await list_market_opportunities(session, crop_name, state, district)
    return APIResponse(message=f"Found {len(results)} market opportunity option(s).", data=results)


@router.post(
    "/recommendations",
    response_model=APIResponse[list[ValueAdditionAnalysisRead]],
    summary="Rank processing paths by expected incremental return",
)
async def recommend_products(
    payload: ValueAdditionRecommendationRequest,
    _current_user=_farmer,
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[list[ValueAdditionAnalysisRead]]:
    results = await recommend_value_addition(session, payload)
    if not results:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No processing options found for this crop.")
    return APIResponse(message="Value addition options ranked using transparent cost and price assumptions.", data=results)


@router.post(
    "/cost-analysis",
    response_model=APIResponse[ValueAdditionAnalysisRead],
    summary="Calculate value addition cost, break-even and ROI",
)
async def cost_analysis(
    payload: CostAnalysisRequest,
    _current_user=_farmer,
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[ValueAdditionAnalysisRead]:
    option = await get_product_option(session, payload.crop_name, payload.product_name)
    if option is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop processing option not found.")
    result = await analyze_product(session, option, payload)
    return APIResponse(message="Value addition cost-benefit analysis computed.", data=result)
