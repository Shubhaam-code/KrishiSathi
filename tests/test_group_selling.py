"""End-to-end tests for authenticated group selling and coordination."""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.api.main import app
from src.core.config import get_settings
from src.database import get_db_session
from src.models import Base


@pytest.fixture
def app_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "data_store_path", str(tmp_path / "auth.sqlite3"))
    monkeypatch.setattr(settings, "jwt_secret_key", "c" * 64)
    monkeypatch.setattr(settings, "jwt_algorithm", "HS256")

    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'domain.sqlite3'}")
    factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async def create_tables() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

    asyncio.run(create_tables())

    async def override_session():
        async with factory() as session:
            yield session

    app.dependency_overrides[get_db_session] = override_session
    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.pop(get_db_session, None)
        asyncio.run(engine.dispose())


def register_farmer(client: TestClient, username: str) -> dict[str, str]:
    password = "StrongFarmerPass123"
    response = client.post("/api/v1/auth/register", json={"username": username, "email": f"{username}@example.com", "password": password})
    assert response.status_code == 201, response.text
    login = client.post("/api/v1/auth/login", json={"username": username, "password": password})
    assert login.status_code == 200, login.text
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def register_buyer(client: TestClient) -> dict[str, str]:
    data = {
        "username": "bulk_buyer",
        "password": "StrongBuyerPass123",
        "full_name": "Bhopal Grain Buyer",
        "email": "bulkbuyer@example.com",
        "phone": "+919900000009",
        "state": "Madhya Pradesh",
        "district": "Bhopal",
    }
    registered = client.post("/api/v1/auth/register/buyer", json=data)
    assert registered.status_code == 201, registered.text
    logged_in = client.post(
        "/api/v1/auth/login", json={"username": data["username"], "password": data["password"]}
    )
    assert logged_in.status_code == 200, logged_in.text
    return {"Authorization": f"Bearer {logged_in.json()['access_token']}"}


def group_payload(**overrides) -> dict:
    return {
        "crop_name": "Wheat",
        "variety": "Lokwan",
        "contribution_quintals": 10,
        "target_price_per_quintal": 2200,
        "min_contribution_quintals": 5,
        "state": "Madhya Pradesh",
        "district": "Bhopal",
        "description": "Collective wheat sale",
        **overrides,
    }


def test_group_creation_search_join_aggregate_leave_and_owner_controls(app_client: TestClient) -> None:
    creator = register_farmer(app_client, "group_creator")
    member = register_farmer(app_client, "group_member")
    outsider = register_farmer(app_client, "group_outsider")

    created = app_client.post("/api/v1/groups", json=group_payload(), headers=creator)
    assert created.status_code == 201, created.text
    group = created.json()["data"]
    group_id = group["id"]
    assert group["quantity_quintals"] == 10
    assert group["member_count"] == 1

    found = app_client.get(
        "/api/v1/groups?crop_name=Wheat&state=Madhya%20Pradesh&district=Bhopal",
        headers=outsider,
    )
    assert found.status_code == 200
    assert found.json()["data"][0]["id"] == group_id

    joined = app_client.post(
        f"/api/v1/groups/{group_id}/members", json={"quantity_quintals": 15}, headers=member
    )
    assert joined.status_code == 200, joined.text
    assert joined.json()["data"]["quantity_quintals"] == 25
    assert joined.json()["data"]["member_count"] == 2
    duplicate = app_client.post(
        f"/api/v1/groups/{group_id}/members", json={"quantity_quintals": 15}, headers=member
    )
    assert duplicate.status_code == 409
    too_small = app_client.post(
        f"/api/v1/groups/{group_id}/members", json={"quantity_quintals": 2}, headers=outsider
    )
    assert too_small.status_code == 409

    roster = app_client.get(f"/api/v1/groups/{group_id}/members", headers=outsider)
    assert roster.status_code == 403
    roster = app_client.get(f"/api/v1/groups/{group_id}/members", headers=creator)
    assert roster.status_code == 200
    assert sum(row["quantity_quintals"] for row in roster.json()["data"]) == 25

    unauthorized_update = app_client.patch(
        f"/api/v1/groups/{group_id}", json={"target_price_per_quintal": 2300}, headers=member
    )
    assert unauthorized_update.status_code == 403
    updated = app_client.patch(
        f"/api/v1/groups/{group_id}",
        json={"target_price_per_quintal": 2300, "status": "closed"},
        headers=creator,
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["data"]["status"] == "closed"
    assert app_client.post(
        f"/api/v1/groups/{group_id}/members", json={"quantity_quintals": 10}, headers=outsider
    ).status_code == 409


def test_group_messages_notifications_and_member_privacy(app_client: TestClient) -> None:
    creator = register_farmer(app_client, "message_creator")
    member = register_farmer(app_client, "message_member")
    outsider = register_farmer(app_client, "message_outsider")
    created = app_client.post("/api/v1/groups", json=group_payload(), headers=creator)
    group_id = created.json()["data"]["id"]
    app_client.post(
        f"/api/v1/groups/{group_id}/members", json={"quantity_quintals": 8}, headers=member
    )

    notifications = app_client.get("/api/v1/groups/notifications?unread_only=true", headers=creator)
    assert notifications.status_code == 200
    assert notifications.json()["data"][0]["is_read"] is False
    notification_id = notifications.json()["data"][0]["id"]
    marked = app_client.patch(
        f"/api/v1/groups/notifications/{notification_id}/read", headers=creator
    )
    assert marked.status_code == 200
    assert app_client.get(
        "/api/v1/groups/notifications?unread_only=true", headers=creator
    ).json()["data"] == []
    assert app_client.patch(
        f"/api/v1/groups/notifications/{notification_id}/read", headers=member
    ).status_code == 404

    sent = app_client.post(
        f"/api/v1/groups/{group_id}/messages", json={"body": "Ready for collection"}, headers=member
    )
    assert sent.status_code == 201, sent.text
    assert sent.json()["data"]["body"] == "Ready for collection"
    messages = app_client.get(f"/api/v1/groups/{group_id}/messages", headers=creator)
    assert messages.status_code == 200
    assert messages.json()["data"][0]["sender_name"] == "message_member"
    assert app_client.get(f"/api/v1/groups/{group_id}/messages", headers=outsider).status_code == 403
    assert app_client.post(
        f"/api/v1/groups/{group_id}/messages", json={"body": "intrude"}, headers=outsider
    ).status_code == 403


def test_bulk_buyer_matching_uses_group_total_crop_location_and_target_price(app_client: TestClient) -> None:
    buyer_headers = register_buyer(app_client)
    profile = app_client.post(
        "/api/v1/buyers/profiles",
        json={
            "state": "Madhya Pradesh", "district": "Bhopal", "max_distance_km": 100,
            "requirements": [{
                "crop_name": "Wheat", "variety": "Lokwan", "min_quantity_quintals": 20,
                "max_quantity_quintals": 60, "min_price_per_quintal": 2250,
            }],
        },
        headers=buyer_headers,
    )
    assert profile.status_code == 201, profile.text

    farmer_one = register_farmer(app_client, "bulk_farmer_one")
    farmer_two = register_farmer(app_client, "bulk_farmer_two")
    outsider = register_farmer(app_client, "bulk_group_outsider")
    created = app_client.post("/api/v1/groups", json=group_payload(), headers=farmer_one)
    group_id = created.json()["data"]["id"]
    app_client.post(
        f"/api/v1/groups/{group_id}/members", json={"quantity_quintals": 15}, headers=farmer_two
    )

    matches = app_client.get(f"/api/v1/groups/{group_id}/buyers", headers=farmer_one)
    assert matches.status_code == 200, matches.text
    assert [item["buyer_name"] for item in matches.json()["data"]] == ["Bhopal Grain Buyer"]
    assert matches.json()["data"][0]["min_price_per_quintal"] == 2250
    assert app_client.get(
        f"/api/v1/groups/{group_id}/buyers", headers=outsider
    ).status_code == 403
    assert app_client.get(
        f"/api/v1/groups/{group_id}/buyers", headers=buyer_headers
    ).status_code == 403

    too_high_target = app_client.patch(
        f"/api/v1/groups/{group_id}", json={"target_price_per_quintal": 2400}, headers=farmer_one
    )
    assert too_high_target.status_code == 200
    assert app_client.get(f"/api/v1/groups/{group_id}/buyers", headers=farmer_one).json()["data"] == []


def test_buyer_and_missing_token_cannot_use_farmer_group_apis(app_client: TestClient) -> None:
    response = app_client.post("/api/v1/groups", json=group_payload())
    assert response.status_code == 401

    buyer_headers = register_buyer(app_client)
    response = app_client.post("/api/v1/groups", json=group_payload(), headers=buyer_headers)
    assert response.status_code == 403


def test_expired_groups_are_not_listed_and_cannot_be_joined(app_client: TestClient) -> None:
    creator = register_farmer(app_client, "expired_group_creator")
    member = register_farmer(app_client, "expired_group_member")
    created = app_client.post(
        "/api/v1/groups",
        json=group_payload(expires_at=(datetime.now(timezone.utc) - timedelta(days=1)).isoformat()),
        headers=creator,
    )
    assert created.status_code == 201, created.text
    group_id = created.json()["data"]["id"]

    listed = app_client.get("/api/v1/groups", headers=member)
    assert listed.status_code == 200
    assert all(item["id"] != group_id for item in listed.json()["data"])
    joined = app_client.post(
        f"/api/v1/groups/{group_id}/members",
        json={"quantity_quintals": 5},
        headers=member,
    )
    assert joined.status_code == 409
    assert "expired" in joined.text.lower()


def test_leave_removes_contribution_and_notifies_remaining_members(app_client: TestClient) -> None:
    creator = register_farmer(app_client, "leave_group_creator")
    member = register_farmer(app_client, "leave_group_member")
    created = app_client.post("/api/v1/groups", json=group_payload(), headers=creator)
    group_id = created.json()["data"]["id"]
    app_client.post(
        f"/api/v1/groups/{group_id}/members", json={"quantity_quintals": 8}, headers=member
    )

    creator_cannot_leave = app_client.delete(
        f"/api/v1/groups/{group_id}/members/me", headers=creator
    )
    assert creator_cannot_leave.status_code == 409
    left = app_client.delete(f"/api/v1/groups/{group_id}/members/me", headers=member)
    assert left.status_code == 204
    refreshed = app_client.get(f"/api/v1/groups/{group_id}", headers=creator)
    assert refreshed.json()["data"]["quantity_quintals"] == 10
    assert refreshed.json()["data"]["member_count"] == 1
    notifications = app_client.get("/api/v1/groups/notifications", headers=creator)
    assert any("withdrew" in item["message"] for item in notifications.json()["data"])
    assert app_client.delete(
        f"/api/v1/groups/{group_id}/members/me", headers=member
    ).status_code == 404


def test_group_messages_reject_whitespace_only_content(app_client: TestClient) -> None:
    farmer = register_farmer(app_client, "blank_message_farmer")
    created = app_client.post("/api/v1/groups", json=group_payload(), headers=farmer)
    group_id = created.json()["data"]["id"]
    response = app_client.post(
        f"/api/v1/groups/{group_id}/messages", json={"body": "   \n  "}, headers=farmer
    )
    assert response.status_code == 422
