"""Transactions and business rules for farmer group selling."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.auth.repository import get_user_by_id
from src.models import (
    GroupListing,
    GroupListingMember,
    GroupMessage,
    GroupNotification,
    ListingStatus,
    User,
    UserRole,
)
from src.modules.buyer_recommendation.schemas import BuyerRecommendationRequest
from src.modules.buyer_recommendation.service import recommend_buyers
from src.modules.group_selling.schemas import GroupCreate, GroupJoin, GroupUpdate


async def resolve_farmer_account(
    session: AsyncSession, auth_user_id: str, username: str
) -> Optional[User]:
    """Link an existing Farmer auth identity to the domain user table on first use."""
    account = await session.scalar(
        select(User).where(User.auth_user_id == auth_user_id)
    )
    if account is not None:
        return account if account.role == UserRole.FARMER and account.is_active else None

    auth_user = get_user_by_id(auth_user_id)
    if auth_user is None or auth_user.get("role") != "farmer":
        return None
    account = User(
        auth_user_id=auth_user_id,
        full_name=username,
        email=f"{auth_user_id}@auth.krishisathi.local",
        password_hash=auth_user["password_hash"],
        role=UserRole.FARMER,
        is_active=True,
    )
    session.add(account)
    await session.flush()
    return account


def _listing_payload(listing: GroupListing) -> dict[str, Any]:
    return {
        "id": listing.id,
        "creator_id": listing.creator_id,
        "crop_name": listing.crop_name,
        "variety": listing.variety,
        "quantity_quintals": listing.quantity_quintals,
        "target_price_per_quintal": listing.target_price_per_quintal,
        "min_contribution_quintals": listing.min_contribution_quintals,
        "state": listing.state,
        "district": listing.district,
        "status": listing.status,
        "expires_at": listing.expires_at,
        "description": listing.description,
        "member_count": len(listing.members),
        "created_at": listing.created_at,
        "updated_at": listing.updated_at,
    }


async def _load_listing(session: AsyncSession, listing_id: int) -> Optional[GroupListing]:
    return await session.scalar(
        select(GroupListing)
        .options(selectinload(GroupListing.members))
        .where(GroupListing.id == listing_id)
    )


async def _is_member(session: AsyncSession, listing_id: int, farmer_id: int) -> bool:
    return await session.scalar(
        select(GroupListingMember.id).where(
            GroupListingMember.listing_id == listing_id,
            GroupListingMember.farmer_id == farmer_id,
        )
    ) is not None


async def _notify_members(
    session: AsyncSession,
    listing_id: int,
    message: str,
    exclude_farmer_id: Optional[int] = None,
) -> None:
    member_ids = list(
        (await session.scalars(
            select(GroupListingMember.farmer_id).where(
                GroupListingMember.listing_id == listing_id
            )
        )).all()
    )
    for farmer_id in member_ids:
        if farmer_id != exclude_farmer_id:
            session.add(
                GroupNotification(
                    listing_id=listing_id,
                    recipient_id=farmer_id,
                    message=message,
                )
            )


async def create_group(
    session: AsyncSession, farmer: User, payload: GroupCreate
) -> dict[str, Any]:
    """Create a crop/location group and record its creator's produce contribution."""
    listing = GroupListing(
        creator_id=farmer.id,
        crop_name=payload.crop_name.strip(),
        variety=payload.variety.strip() if payload.variety else None,
        quantity_quintals=payload.contribution_quintals,
        target_price_per_quintal=payload.target_price_per_quintal,
        min_contribution_quintals=payload.min_contribution_quintals,
        state=payload.state.strip(),
        district=payload.district.strip(),
        status=ListingStatus.OPEN,
        expires_at=payload.expires_at,
        description=payload.description.strip() if payload.description else None,
    )
    listing.members.append(
        GroupListingMember(farmer_id=farmer.id, quantity_quintals=payload.contribution_quintals)
    )
    session.add(listing)
    await session.commit()
    return _listing_payload(await _load_listing(session, listing.id))


async def list_groups(
    session: AsyncSession,
    crop_name: Optional[str] = None,
    state: Optional[str] = None,
    district: Optional[str] = None,
    status: ListingStatus = ListingStatus.OPEN,
    limit: int = 50,
) -> list[dict[str, Any]]:
    """Find open groups by crop and locality so farmers can join a matching group."""
    stmt = (
        select(GroupListing)
        .options(selectinload(GroupListing.members))
        .where(GroupListing.status == status)
    )
    if status == ListingStatus.OPEN:
        now = datetime.now(timezone.utc)
        stmt = stmt.where(or_(GroupListing.expires_at.is_(None), GroupListing.expires_at > now))
    if crop_name:
        stmt = stmt.where(GroupListing.crop_name.ilike(crop_name.strip()))
    if state:
        stmt = stmt.where(GroupListing.state.ilike(state.strip()))
    if district:
        stmt = stmt.where(GroupListing.district.ilike(district.strip()))
    rows = (await session.scalars(stmt.order_by(GroupListing.created_at.desc()).limit(limit))).all()
    return [_listing_payload(row) for row in rows]


async def get_group(session: AsyncSession, listing_id: int) -> Optional[dict[str, Any]]:
    listing = await _load_listing(session, listing_id)
    return _listing_payload(listing) if listing else None


async def join_group(
    session: AsyncSession, listing_id: int, farmer: User, payload: GroupJoin
) -> dict[str, Any]:
    """Join an open group and atomically add the contribution to its total."""
    listing = await session.get(GroupListing, listing_id)
    if listing is None:
        raise LookupError("Group listing not found.")
    if listing.status != ListingStatus.OPEN:
        raise ValueError("Only open groups can accept contributions.")
    if listing.expires_at is not None:
        expiry = listing.expires_at
        if expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=timezone.utc)
        if expiry <= datetime.now(timezone.utc):
            raise ValueError("This group listing has expired.")
    if payload.quantity_quintals < listing.min_contribution_quintals:
        raise ValueError("Contribution is below this group's minimum.")
    if await _is_member(session, listing_id, farmer.id):
        raise RuntimeError("Farmer has already joined this group.")

    session.add(
        GroupListingMember(
            listing_id=listing_id,
            farmer_id=farmer.id,
            quantity_quintals=payload.quantity_quintals,
        )
    )
    result = await session.execute(
        update(GroupListing)
        .where(GroupListing.id == listing_id, GroupListing.status == ListingStatus.OPEN)
        .values(quantity_quintals=GroupListing.quantity_quintals + payload.quantity_quintals)
    )
    if result.rowcount != 1:
        await session.rollback()
        raise ValueError("This group listing is no longer open.")
    await _notify_members(
        session,
        listing_id,
        f"A farmer joined the group with {payload.quantity_quintals:g} quintals.",
        exclude_farmer_id=farmer.id,
    )
    await session.commit()
    return await get_group(session, listing_id)


async def leave_group(session: AsyncSession, listing_id: int, farmer: User) -> bool:
    """Withdraw one farmer's produce and notify the remaining group members."""
    listing = await session.get(GroupListing, listing_id)
    if listing is None:
        raise LookupError("Group listing not found.")
    if listing.creator_id == farmer.id:
        raise ValueError("The group creator cannot leave; close or cancel the group instead.")
    member = await session.scalar(
        select(GroupListingMember).where(
            GroupListingMember.listing_id == listing_id,
            GroupListingMember.farmer_id == farmer.id,
        )
    )
    if member is None:
        return False
    quantity = member.quantity_quintals
    await session.delete(member)
    await session.execute(
        update(GroupListing)
        .where(GroupListing.id == listing_id)
        .values(quantity_quintals=GroupListing.quantity_quintals - quantity)
    )
    await _notify_members(
        session, listing_id, "A farmer withdrew their contribution from the group.", farmer.id
    )
    await session.commit()
    return True


async def update_group(
    session: AsyncSession, listing_id: int, farmer: User, payload: GroupUpdate
) -> Optional[dict[str, Any]]:
    """Allow the creator to update sale terms or manage the group's lifecycle."""
    listing = await session.get(GroupListing, listing_id)
    if listing is None:
        return None
    if listing.creator_id != farmer.id:
        raise PermissionError("Only the group creator can update this listing.")
    changes = payload.model_dump(exclude_unset=True)
    new_minimum = changes.get("min_contribution_quintals")
    if new_minimum is not None:
        too_small = await session.scalar(
            select(GroupListingMember.id)
            .where(
                GroupListingMember.listing_id == listing_id,
                GroupListingMember.quantity_quintals < new_minimum,
            )
            .limit(1)
        )
        if too_small is not None:
            raise ValueError("New minimum exceeds an existing member contribution.")
    for key, value in changes.items():
        setattr(listing, key, value)
    await session.commit()
    return await get_group(session, listing_id)


async def group_members(
    session: AsyncSession, listing_id: int, farmer_id: int
) -> Optional[list[dict[str, Any]]]:
    if await _load_listing(session, listing_id) is None:
        return None
    if not await _is_member(session, listing_id, farmer_id):
        raise PermissionError("Only group members can view the member roster.")
    members = (await session.scalars(
        select(GroupListingMember)
        .options(selectinload(GroupListingMember.farmer))
        .where(GroupListingMember.listing_id == listing_id)
        .order_by(GroupListingMember.created_at)
    )).all()
    return [
        {
            "farmer_id": member.farmer_id,
            "farmer_name": member.farmer.full_name,
            "quantity_quintals": member.quantity_quintals,
            "joined_at": member.created_at,
        }
        for member in members
    ]


async def group_messages(
    session: AsyncSession, listing_id: int, farmer_id: int
) -> Optional[list[dict[str, Any]]]:
    if await _load_listing(session, listing_id) is None:
        return None
    if not await _is_member(session, listing_id, farmer_id):
        raise PermissionError("Only group members can view messages.")
    messages = (await session.scalars(
        select(GroupMessage)
        .options(selectinload(GroupMessage.sender))
        .where(GroupMessage.listing_id == listing_id)
        .order_by(GroupMessage.created_at, GroupMessage.id)
    )).all()
    return [
        {
            "id": item.id,
            "listing_id": item.listing_id,
            "sender_id": item.sender_id,
            "sender_name": item.sender.full_name,
            "body": item.body,
            "created_at": item.created_at,
        }
        for item in messages
    ]


async def send_group_message(
    session: AsyncSession, listing_id: int, farmer: User, body: str
) -> Optional[dict[str, Any]]:
    if await _load_listing(session, listing_id) is None:
        return None
    if not await _is_member(session, listing_id, farmer.id):
        raise PermissionError("Only group members can send messages.")
    message = GroupMessage(listing_id=listing_id, sender_id=farmer.id, body=body.strip())
    session.add(message)
    await _notify_members(
        session, listing_id, f"New group message from {farmer.full_name}.", farmer.id
    )
    await session.commit()
    return {
        "id": message.id,
        "listing_id": listing_id,
        "sender_id": farmer.id,
        "sender_name": farmer.full_name,
        "body": message.body,
        "created_at": message.created_at,
    }


async def group_notifications(
    session: AsyncSession, farmer_id: int, unread_only: bool, limit: int
) -> list[dict[str, Any]]:
    stmt = select(GroupNotification).where(GroupNotification.recipient_id == farmer_id)
    if unread_only:
        stmt = stmt.where(GroupNotification.is_read.is_(False))
    rows = (await session.scalars(
        stmt.order_by(GroupNotification.created_at.desc()).limit(limit)
    )).all()
    return [
        {
            "id": row.id,
            "listing_id": row.listing_id,
            "message": row.message,
            "is_read": row.is_read,
            "created_at": row.created_at,
        }
        for row in rows
    ]


async def mark_notification_read(
    session: AsyncSession, farmer_id: int, notification_id: int
) -> bool:
    notification = await session.scalar(
        select(GroupNotification).where(
            GroupNotification.id == notification_id,
            GroupNotification.recipient_id == farmer_id,
        )
    )
    if notification is None:
        return False
    notification.is_read = True
    await session.commit()
    return True


async def bulk_buyer_matches(
    session: AsyncSession, listing_id: int, farmer_id: int
) -> Optional[list[dict[str, Any]]]:
    listing = await session.get(GroupListing, listing_id)
    if listing is None:
        return None
    if not await _is_member(session, listing_id, farmer_id):
        raise PermissionError("Only group members can request buyer matches.")
    request = BuyerRecommendationRequest(
        crop_name=listing.crop_name,
        variety=listing.variety,
        quantity_quintals=listing.quantity_quintals,
        state=listing.state,
        district=listing.district,
    )
    matches = await recommend_buyers(session, request)
    return [
        match
        for match in matches
        if match["min_price_per_quintal"] is None
        or match["min_price_per_quintal"] >= listing.target_price_per_quintal
    ]
