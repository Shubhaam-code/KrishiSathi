"""Authenticated APIs for farmer groups, messages, notifications, and bulk buyers."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import APIResponse
from src.auth.dependencies import require_roles
from src.auth.schemas import UserResponse, UserRole as AuthUserRole
from src.database import get_db_session
from src.models.enums import ListingStatus
from src.modules.buyer_recommendation.schemas import BuyerRecommendationRead
from src.modules.group_selling.schemas import (
    GroupCreate,
    GroupJoin,
    GroupListingRead,
    GroupMemberRead,
    GroupMessageCreate,
    GroupMessageRead,
    GroupNotificationRead,
    GroupUpdate,
)
from src.modules.group_selling.service import (
    bulk_buyer_matches,
    create_group,
    get_group,
    group_members,
    group_messages,
    group_notifications,
    join_group,
    leave_group,
    list_groups,
    mark_notification_read,
    resolve_farmer_account,
    send_group_message,
    update_group,
)

router = APIRouter(prefix="/groups", tags=["Group Selling"])


async def _farmer_account(session: AsyncSession, current_user: UserResponse):
    farmer = await resolve_farmer_account(session, current_user.id, current_user.username)
    if farmer is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Active farmer account required.")
    return farmer


@router.post(
    "",
    response_model=APIResponse[GroupListingRead],
    status_code=status.HTTP_201_CREATED,
    summary="Create a produce group",
)
async def create_farmer_group(
    payload: GroupCreate,
    current_user: UserResponse = Depends(require_roles(AuthUserRole.FARMER)),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[GroupListingRead]:
    farmer = await _farmer_account(session, current_user)
    group = await create_group(session, farmer, payload)
    return APIResponse(message="Group created with creator contribution.", data=GroupListingRead(**group))


@router.get(
    "",
    response_model=APIResponse[list[GroupListingRead]],
    summary="Find groups by crop and location",
)
async def find_groups(
    crop_name: str | None = Query(default=None, min_length=1, max_length=100),
    state: str | None = Query(default=None, min_length=1, max_length=80),
    district: str | None = Query(default=None, min_length=1, max_length=80),
    group_status: ListingStatus = Query(default=ListingStatus.OPEN, alias="status"),
    limit: int = Query(default=50, ge=1, le=100),
    current_user: UserResponse = Depends(require_roles(AuthUserRole.FARMER)),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[list[GroupListingRead]]:
    await _farmer_account(session, current_user)
    groups = await list_groups(session, crop_name, state, district, group_status, limit)
    return APIResponse(message=f"Found {len(groups)} group(s).", data=[GroupListingRead(**item) for item in groups])


@router.get(
    "/notifications",
    response_model=APIResponse[list[GroupNotificationRead]],
    summary="List the farmer's group notifications",
)
async def read_notifications(
    unread_only: bool = Query(default=False),
    limit: int = Query(default=50, ge=1, le=100),
    current_user: UserResponse = Depends(require_roles(AuthUserRole.FARMER)),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[list[GroupNotificationRead]]:
    farmer = await _farmer_account(session, current_user)
    items = await group_notifications(session, farmer.id, unread_only, limit)
    return APIResponse(message=f"Found {len(items)} notification(s).", data=items)


@router.patch(
    "/notifications/{notification_id}/read",
    response_model=APIResponse[dict[str, bool]],
    summary="Mark one of the farmer's notifications as read",
)
async def read_notification(
    notification_id: int,
    current_user: UserResponse = Depends(require_roles(AuthUserRole.FARMER)),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[dict[str, bool]]:
    farmer = await _farmer_account(session, current_user)
    if not await mark_notification_read(session, farmer.id, notification_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found.")
    return APIResponse(message="Notification marked as read.", data={"is_read": True})


@router.get(
    "/{listing_id}",
    response_model=APIResponse[GroupListingRead],
    summary="Get a group listing",
)
async def read_group(
    listing_id: int,
    current_user: UserResponse = Depends(require_roles(AuthUserRole.FARMER)),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[GroupListingRead]:
    await _farmer_account(session, current_user)
    group = await get_group(session, listing_id)
    if group is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Group listing not found.")
    return APIResponse(message="Group listing retrieved.", data=GroupListingRead(**group))


@router.patch(
    "/{listing_id}",
    response_model=APIResponse[GroupListingRead],
    summary="Update group terms or status",
)
async def change_group(
    listing_id: int,
    payload: GroupUpdate,
    current_user: UserResponse = Depends(require_roles(AuthUserRole.FARMER)),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[GroupListingRead]:
    farmer = await _farmer_account(session, current_user)
    try:
        group = await update_group(session, listing_id, farmer, payload)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    if group is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Group listing not found.")
    return APIResponse(message="Group listing updated.", data=GroupListingRead(**group))


@router.post(
    "/{listing_id}/members",
    response_model=APIResponse[GroupListingRead],
    summary="Join an open group with a produce contribution",
)
async def join_farmer_group(
    listing_id: int,
    payload: GroupJoin,
    current_user: UserResponse = Depends(require_roles(AuthUserRole.FARMER)),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[GroupListingRead]:
    farmer = await _farmer_account(session, current_user)
    try:
        group = await join_group(session, listing_id, farmer, payload)
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Farmer already joined this group.") from exc
    return APIResponse(message="Contribution added to the group.", data=GroupListingRead(**group))


@router.delete(
    "/{listing_id}/members/me",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Withdraw the farmer's contribution",
)
async def leave_farmer_group(
    listing_id: int,
    current_user: UserResponse = Depends(require_roles(AuthUserRole.FARMER)),
    session: AsyncSession = Depends(get_db_session),
) -> Response:
    farmer = await _farmer_account(session, current_user)
    try:
        removed = await leave_group(session, listing_id, farmer)
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    if not removed:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farmer is not a member of this group.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/{listing_id}/members",
    response_model=APIResponse[list[GroupMemberRead]],
    summary="List group members and their contributions",
)
async def read_members(
    listing_id: int,
    current_user: UserResponse = Depends(require_roles(AuthUserRole.FARMER)),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[list[GroupMemberRead]]:
    farmer = await _farmer_account(session, current_user)
    try:
        members = await group_members(session, listing_id, farmer.id)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    if members is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Group listing not found.")
    return APIResponse(message=f"Found {len(members)} member(s).", data=members)


@router.get(
    "/{listing_id}/buyers",
    response_model=APIResponse[list[BuyerRecommendationRead]],
    summary="Find buyers for the group's aggregated produce",
)
async def match_bulk_buyers(
    listing_id: int,
    current_user: UserResponse = Depends(require_roles(AuthUserRole.FARMER)),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[list[BuyerRecommendationRead]]:
    farmer = await _farmer_account(session, current_user)
    try:
        matches = await bulk_buyer_matches(session, listing_id, farmer.id)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    if matches is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Group listing not found.")
    return APIResponse(message=f"Found {len(matches)} bulk buyer match(es).", data=matches)


@router.get(
    "/{listing_id}/messages",
    response_model=APIResponse[list[GroupMessageRead]],
    summary="Read group messages",
)
async def read_messages(
    listing_id: int,
    current_user: UserResponse = Depends(require_roles(AuthUserRole.FARMER)),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[list[GroupMessageRead]]:
    farmer = await _farmer_account(session, current_user)
    try:
        messages = await group_messages(session, listing_id, farmer.id)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    if messages is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Group listing not found.")
    return APIResponse(message=f"Found {len(messages)} message(s).", data=messages)


@router.post(
    "/{listing_id}/messages",
    response_model=APIResponse[GroupMessageRead],
    status_code=status.HTTP_201_CREATED,
    summary="Send a group message",
)
async def post_message(
    listing_id: int,
    payload: GroupMessageCreate,
    current_user: UserResponse = Depends(require_roles(AuthUserRole.FARMER)),
    session: AsyncSession = Depends(get_db_session),
) -> APIResponse[GroupMessageRead]:
    farmer = await _farmer_account(session, current_user)
    try:
        message = await send_group_message(session, listing_id, farmer, payload.body)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    if message is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Group listing not found.")
    return APIResponse(message="Group message sent.", data=GroupMessageRead(**message))

