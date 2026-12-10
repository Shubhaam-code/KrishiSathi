"""Authentication, authorization, and ownership tests for buyer matching."""

from __future__ import annotations

import asyncio
import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.api.main import app
from src.auth.repository import initialize_users_table
from src.auth.security import decode_access_token
from src.core.config import get_settings
from src.database import get_db_session
from src.models import Base


BUYER_REGISTRATION = {
    "username": "grain_buyer",
    "password": "StrongBuyerPass123",
    "full_name": "Central Grain Procurement",
    "email": "buyer@example.com",
    "phone": "+919900000001",
    "state": "Madhya Pradesh",
    "district": "Bhopal",
}
FARMER_REGISTRATION = {"username": "farmer_one", "email": "farmer_one@example.com", "password": "StrongFarmerPass123"}
BUYER_PROFILE = {
    "state": "Madhya Pradesh",
    "district": "Bhopal",
    "latitude": 23.26,
    "longitude": 77.42,
    "max_distance_km": 100,
    "requirements": [{
        "crop_name": "Wheat", "variety": "Lokwan",
        "min_quantity_quintals": 10, "max_quantity_quintals": 100,
        "min_price_per_quintal": 2200,
    }],
}


@pytest.fixture
def app_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "data_store_path", str(tmp_path / "auth.sqlite3"))
    monkeypatch.setattr(settings, "jwt_secret_key", "b" * 64)
    monkeypatch.setattr(settings, "jwt_algorithm", "HS256")

    db_url = f"sqlite+aiosqlite:///{tmp_path / 'domain.sqlite3'}"
    engine = create_async_engine(db_url)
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


def register_buyer(client: TestClient, username: str = "grain_buyer", email: str = "buyer@example.com") -> dict:
    phone = "+919900000001" if username == "grain_buyer" else "+919900000002"
    data = {**BUYER_REGISTRATION, "username": username, "email": email, "phone": phone}
    response = client.post("/api/v1/auth/register/buyer", json=data)
    assert response.status_code == 201, response.text
    assert response.json()["role"] == "buyer"
    return data


def login(client: TestClient, username: str, password: str) -> dict[str, str]:
    response = client.post("/api/v1/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_buyer_registers_and_logs_in_through_shared_auth(app_client: TestClient) -> None:
    data = register_buyer(app_client)
    wrong_password = app_client.post(
        "/api/v1/auth/login",
        json={"username": data["username"], "password": "IncorrectPassword123"},
    )
    assert wrong_password.status_code == 401
    headers = login(app_client, data["username"], data["password"])
    me = app_client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["role"] == "buyer"
    token = headers["Authorization"].split()[1]
    assert me.json()["id"] == decode_access_token(token)["sub"]


@pytest.mark.parametrize("method,path", [
    ("post", "/api/v1/buyers/profiles"),
    ("get", "/api/v1/buyers/profiles/me"),
    ("put", "/api/v1/buyers/profiles/me"),
    ("delete", "/api/v1/buyers/profiles/me"),
    ("post", "/api/v1/buyers/recommendations"),
])
def test_all_buyer_feature_routes_require_authentication(
    app_client: TestClient, method: str, path: str
) -> None:
    response = app_client.request(
        method.upper(), path, json=BUYER_PROFILE if method in ("post", "put") else None
    )
    assert response.status_code == 401


def test_buyer_profile_crud_uses_authenticated_owner(app_client: TestClient) -> None:
    first = register_buyer(app_client)
    first_headers = login(app_client, first["username"], first["password"])
    created = app_client.post("/api/v1/buyers/profiles", json=BUYER_PROFILE, headers=first_headers)
    assert created.status_code == 201, created.text
    assert created.json()["data"]["buyer_user_id"]

    fetched = app_client.get("/api/v1/buyers/profiles/me", headers=first_headers)
    assert fetched.status_code == 200
    assert fetched.json()["data"]["requirements"][0]["crop_name"] == "Wheat"

    second = register_buyer(app_client, "second_buyer", "buyer2@example.com")
    second_headers = login(app_client, second["username"], second["password"])
    assert app_client.get("/api/v1/buyers/profiles/me", headers=second_headers).status_code == 404

    second_profile = {**BUYER_PROFILE, "district": "Indore"}
    assert app_client.post(
        "/api/v1/buyers/profiles", json=second_profile, headers=second_headers
    ).status_code == 201
    second_update = {**BUYER_PROFILE, "district": "Jabalpur"}
    assert app_client.put(
        "/api/v1/buyers/profiles/me", json=second_update, headers=second_headers
    ).status_code == 200
    assert app_client.get(
        "/api/v1/buyers/profiles/me", headers=first_headers
    ).json()["data"]["district"] == "Bhopal"
    assert app_client.get(
        "/api/v1/buyers/profiles/me", headers=second_headers
    ).json()["data"]["district"] == "Jabalpur"

    changed = {**BUYER_PROFILE, "district": "Indore"}
    updated = app_client.put("/api/v1/buyers/profiles/me", json=changed, headers=first_headers)
    assert updated.status_code == 200, updated.text
    assert updated.json()["data"]["district"] == "Indore"
    assert app_client.get(
        "/api/v1/buyers/profiles/me", headers=second_headers
    ).json()["data"]["district"] == "Jabalpur"

    deleted = app_client.delete("/api/v1/buyers/profiles/me", headers=first_headers)
    assert deleted.status_code == 204
    assert app_client.get("/api/v1/buyers/profiles/me", headers=first_headers).status_code == 404


def test_buyer_cannot_spoof_profile_owner_or_manage_another_role(app_client: TestClient) -> None:
    buyer = register_buyer(app_client)
    buyer_headers = login(app_client, buyer["username"], buyer["password"])
    spoofed = {**BUYER_PROFILE, "buyer_user_id": 9999}
    assert app_client.post(
        "/api/v1/buyers/profiles", json=spoofed, headers=buyer_headers
    ).status_code == 422
    assert app_client.post(
        "/api/v1/buyers/recommendations",
        json={"crop_name": "Wheat", "quantity_quintals": 20, "state": "MP", "district": "Bhopal"},
        headers=buyer_headers,
    ).status_code == 403

    app_client.post("/api/v1/auth/register", json=FARMER_REGISTRATION)
    farmer_headers = login(app_client, FARMER_REGISTRATION["username"], FARMER_REGISTRATION["password"])
    assert app_client.get("/api/v1/buyers/profiles/me", headers=farmer_headers).status_code == 403
    assert app_client.post(
        "/api/v1/buyers/profiles", json=BUYER_PROFILE, headers=farmer_headers
    ).status_code == 403

    with sqlite3.connect(get_settings().data_store_path) as connection:
        connection.execute(
            "UPDATE users SET role = ? WHERE username = ?", ("admin", FARMER_REGISTRATION["username"])
        )
    admin_headers = login(app_client, FARMER_REGISTRATION["username"], FARMER_REGISTRATION["password"])
    assert app_client.get("/api/v1/buyers/profiles/me", headers=admin_headers).status_code == 403
    assert app_client.post(
        "/api/v1/buyers/recommendations",
        json={"crop_name": "Wheat", "quantity_quintals": 20, "state": "MP", "district": "Bhopal"},
        headers=admin_headers,
    ).status_code == 403


def test_farmer_can_request_authenticated_buyer_recommendations(app_client: TestClient) -> None:
    buyer = register_buyer(app_client)
    buyer_headers = login(app_client, buyer["username"], buyer["password"])
    assert app_client.post(
        "/api/v1/buyers/profiles", json=BUYER_PROFILE, headers=buyer_headers
    ).status_code == 201
    app_client.post("/api/v1/auth/register", json=FARMER_REGISTRATION)
    farmer_headers = login(app_client, FARMER_REGISTRATION["username"], FARMER_REGISTRATION["password"])

    response = app_client.post(
        "/api/v1/buyers/recommendations",
        json={
            "crop_name": "Wheat", "variety": "Lokwan", "quantity_quintals": 50,
            "state": "Madhya Pradesh", "district": "Bhopal",
            "latitude": 23.2599, "longitude": 77.4126,
        },
        headers=farmer_headers,
    )
    assert response.status_code == 200, response.text
    assert response.json()["data"][0]["buyer_name"] == BUYER_REGISTRATION["full_name"]


def test_auth_sqlite_role_migration_preserves_existing_users(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The legacy CHECK constraint is widened without losing old auth records."""
    auth_db = tmp_path / "legacy_auth.sqlite3"
    with sqlite3.connect(auth_db) as connection:
        connection.execute(
            """CREATE TABLE users (
                id TEXT PRIMARY KEY,
                username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'farmer' CHECK (role IN ('farmer', 'admin')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )"""
        )
        connection.execute(
            "INSERT INTO users (id, username, password_hash, role) VALUES ('old-id', 'old_farmer', 'hash', 'farmer')"
        )
    monkeypatch.setattr(get_settings(), "data_store_path", str(auth_db))
    initialize_users_table()
    with sqlite3.connect(auth_db) as connection:
        old_row = connection.execute("SELECT id, username, password_hash, role FROM users").fetchone()
        connection.execute(
            "INSERT INTO users (id, username, password_hash, role) VALUES ('new-id', 'new_buyer', 'hash2', 'buyer')"
        )
    assert old_row == ("old-id", "old_farmer", "hash", "farmer")
