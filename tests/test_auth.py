"""Automated tests for JWT authentication and RBAC."""

from datetime import datetime, timedelta, timezone
import sqlite3

import jwt
import pytest
from fastapi.testclient import TestClient

from src.api.main import app
from src.core.config import get_settings


BASE = "/api/v1/auth"

USER = {
    "username": "test_farmer",
    "email": "test_farmer@example.com",
    "password": "Test@123",
}

LOGIN = {"username": USER["username"], "password": USER["password"]}


@pytest.fixture
def client(tmp_path, monkeypatch):
    settings = get_settings()

    monkeypatch.setattr(
        settings,
        "data_store_path",
        str(tmp_path / "test_auth.sqlite3"),
    )

    monkeypatch.setattr(
        settings,
        "jwt_secret_key",
        "a" * 64,
    )

    monkeypatch.setattr(
        settings,
        "jwt_algorithm",
        "HS256",
    )

    with TestClient(app) as test_client:
        yield test_client


def login_headers(client):
    response = client.post(
        f"{BASE}/register", json=USER
    )
    assert response.status_code == 201

    response = client.post(
        f"{BASE}/login", json=LOGIN
    )
    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def test_registration(client):
    response = client.post(
        f"{BASE}/register", json=USER
    )

    assert response.status_code == 201
    assert response.json()["role"] == "farmer"
    assert "password" not in response.json()
    assert "password_hash" not in response.json()


def test_duplicate_registration(client):
    client.post(f"{BASE}/register", json=USER)

    response = client.post(
        f"{BASE}/register", json=USER
    )

    assert response.status_code == 409


def test_login(client):
    headers = login_headers(client)

    assert headers["Authorization"].startswith(
        "Bearer "
    )


def test_wrong_password(client):
    client.post(f"{BASE}/register", json=USER)

    response = client.post(
        f"{BASE}/login",
        json={
            "username": "test_farmer",
            "password": "Wrong@123",
        },
    )

    assert response.status_code == 401


def test_authenticated_profile(client):
    headers = login_headers(client)

    response = client.get(
        f"{BASE}/me", headers=headers
    )

    assert response.status_code == 200
    assert response.json()["username"] == "test_farmer"


def test_missing_token(client):
    response = client.get(f"{BASE}/me")

    assert response.status_code == 401


def test_invalid_token(client):
    response = client.get(
        f"{BASE}/me",
        headers={
            "Authorization": "Bearer invalid.jwt.token"
        },
    )

    assert response.status_code == 401


def test_farmer_admin_restriction(client):
    headers = login_headers(client)

    response = client.get(
        f"{BASE}/admin", headers=headers
    )

    assert response.status_code == 403


def test_admin_access(client):
    headers = login_headers(client)

    with sqlite3.connect(
        get_settings().data_store_path
    ) as connection:
        connection.execute(
            "UPDATE users SET role = ? WHERE username = ?",
            ("admin", "test_farmer"),
        )

    response = client.get(
        f"{BASE}/admin", headers=headers
    )

    assert response.status_code == 200


def test_expired_token(client):
    headers = login_headers(client)

    original_token = headers["Authorization"].split()[1]

    settings = get_settings()

    payload = jwt.decode(
        original_token,
        settings.jwt_secret_key,
        algorithms=["HS256"],
    )

    now = datetime.now(timezone.utc)

    payload["iat"] = now - timedelta(minutes=60)
    payload["exp"] = now - timedelta(minutes=30)

    expired_token = jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm="HS256",
    )

    response = client.get(
        f"{BASE}/me",
        headers={
            "Authorization": f"Bearer {expired_token}"
        },
    )

    assert response.status_code == 401


def test_prevent_admin_registration(client):
    response = client.post(
        f"{BASE}/register",
        json={
            **USER,
            "role": "admin",
        },
    )

    assert response.status_code == 422


def test_buyer_registration_is_not_available_through_farmer_route(client):
    response = client.post(
        f"{BASE}/register",
        json={**USER, "role": "buyer"},
    )
    assert response.status_code == 422
