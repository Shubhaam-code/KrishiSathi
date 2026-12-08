"""Market prices API endpoint."""

from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import APIResponse
from src.database import get_db_session
from src.models import MarketPrice
from src.models.schemas import MarketPriceRead

router = APIRouter(prefix="/market", tags=["Market Intelligence"])


class MarketPricesSummary(BaseModel):
    """Aggregated mandi market price response."""

    count: int
    average_modal_price_per_quintal: Optional[float] = None
    highest_modal_price_per_quintal: Optional[float] = None
    lowest_modal_price_per_quintal: Optional[float] = None
    prices: List[MarketPriceRead]


@router.get(
    "/summary",
    response_model=APIResponse[MarketPricesSummary],
    summary="Query stored mandi market price summary",
    description="Retrieve stored crop mandi prices from the SQLAlchemy database filtered by crop name, state, or district.",
)
async def list_market_prices(
    crop_name: Optional[str] = Query(default=None, min_length=1, max_length=100),
    state: Optional[str] = Query(default=None, min_length=1, max_length=80),
    district: Optional[str] = Query(default=None, min_length=1, max_length=80),
    limit: int = Query(default=20, ge=1, le=100),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[MarketPricesSummary]:
    """Query MarketPrice records from the database with optional filters."""
    stmt = select(MarketPrice)
    if crop_name:
        stmt = stmt.where(MarketPrice.crop_name.ilike(f"%{crop_name.strip()}%"))
    if state:
        stmt = stmt.where(MarketPrice.state.ilike(f"%{state.strip()}%"))
    if district:
        stmt = stmt.where(MarketPrice.district.ilike(f"%{district.strip()}%"))

    stmt = stmt.order_by(desc(MarketPrice.price_date), desc(MarketPrice.id)).limit(limit)
    rows = (await session.scalars(stmt)).all()
    price_items = [MarketPriceRead.model_validate(row) for row in rows]

    if price_items:
        modals = [item.modal_price_per_quintal for item in price_items]
        avg_modal = round(sum(modals) / len(modals), 2)
        high_modal = max(modals)
        low_modal = min(modals)
    else:
        avg_modal = None
        high_modal = None
        low_modal = None

    summary = MarketPricesSummary(
        count=len(price_items),
        average_modal_price_per_quintal=avg_modal,
        highest_modal_price_per_quintal=high_modal,
        lowest_modal_price_per_quintal=low_modal,
        prices=price_items,
    )
    return APIResponse(message="Market prices retrieved.", data=summary)
