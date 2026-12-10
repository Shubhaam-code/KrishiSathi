"""Buyer profile management and farmer-to-buyer recommendations."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import APIResponse
from src.auth.dependencies import require_roles
from src.auth.schemas import UserResponse, UserRole as AuthUserRole
from src.database import get_db_session
from src.modules.buyer_recommendation.schemas import (
    BuyerProfileCreate,
    BuyerProfileRead,
    BuyerRecommendationRead,
    BuyerRecommendationRequest,
)
from src.modules.buyer_recommendation.service import (
    create_buyer_profile,
    delete_buyer_profile,
    get_buyer_domain_user,
    get_buyer_profile,
    recommend_buyers,
    update_buyer_profile,
)

router = APIRouter(prefix="/buyers", tags=["Buyer Recommendations"])


@router.post(
    "/profiles",
    response_model=APIResponse[BuyerProfileRead],
    status_code=status.HTTP_201_CREATED,
    summary="Create a buyer procurement profile",
)
async def create_profile(
    payload: BuyerProfileCreate,
    current_user: UserResponse = Depends(require_roles(AuthUserRole.BUYER)),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[BuyerProfileRead]:
    buyer = await get_buyer_domain_user(session, current_user.id)
    if buyer is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Active buyer account required.")
    try:
        await create_buyer_profile(session, buyer.id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc

    profile = await get_buyer_profile(session, buyer.id)
    return APIResponse(message="Buyer profile created.", data=BuyerProfileRead(**profile))


@router.get(
    "/profiles/me",
    response_model=APIResponse[BuyerProfileRead],
    summary="Get a buyer procurement profile",
)
async def read_profile(
    current_user: UserResponse = Depends(require_roles(AuthUserRole.BUYER)),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[BuyerProfileRead]:
    buyer = await get_buyer_domain_user(session, current_user.id)
    if buyer is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Active buyer account required.")
    profile = await get_buyer_profile(session, buyer.id)
    if profile is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Buyer profile not found.")
    return APIResponse(message="Buyer profile retrieved.", data=BuyerProfileRead(**profile))


@router.put(
    "/profiles/me",
    response_model=APIResponse[BuyerProfileRead],
    summary="Update a buyer procurement profile",
)
async def update_profile(
    payload: BuyerProfileCreate,
    current_user: UserResponse = Depends(require_roles(AuthUserRole.BUYER)),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[BuyerProfileRead]:
    buyer = await get_buyer_domain_user(session, current_user.id)
    if buyer is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Active buyer account required.")
    profile = await update_buyer_profile(session, buyer.id, payload)
    if profile is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Buyer profile not found.")
    return APIResponse(message="Buyer profile updated.", data=BuyerProfileRead(**profile))


@router.delete(
    "/profiles/me",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete the authenticated buyer's procurement profile",
)
async def remove_profile(
    current_user: UserResponse = Depends(require_roles(AuthUserRole.BUYER)),
    session: AsyncSession = Depends(get_db_session),
) -> Response:
    buyer = await get_buyer_domain_user(session, current_user.id)
    if buyer is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Active buyer account required.")
    if not await delete_buyer_profile(session, buyer.id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Buyer profile not found.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/recommendations",
    response_model=APIResponse[list[BuyerRecommendationRead]],
    summary="Recommend buyers for a crop listing",
    description=(
        "Match crop and quantity requirements, then rank eligible buyers by distance "
        "or state/district proximity when coordinates are unavailable."
    ),
)
async def buyer_recommendations(
    payload: BuyerRecommendationRequest,
    _current_user: UserResponse = Depends(require_roles(AuthUserRole.FARMER)),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[list[BuyerRecommendationRead]]:
    matches = await recommend_buyers(session, payload)
    return APIResponse(
        message=f"Found {len(matches)} matching buyer(s).",
        data=[BuyerRecommendationRead(**item) for item in matches],
    )
