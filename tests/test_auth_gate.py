"""Login is mandatory for every feature endpoint, and registration requires an email.

These tests run with the real router-level gate (``real_auth`` marker), unlike the
feature tests that bypass it via ``tests/conftest.py``.
"""

from __future__ import annotations

import re
import sqlite3

import pytest
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from src.api.main import create_app
from src.api.routes import PROTECTED_ROUTERS
from src.auth.repository import get_user_by_login, initialize_users_table
from src.core.config import get_settings

pytestmark = pytest.mark.real_auth

API = "/api/v1"
FARMER = {"username": "gate_farmer", "email": "Gate.Farmer@Example.com", "password": "Kisan2026x"}


@pytest.fixture
def client(tmp_path, monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "data_store_path", str(tmp_path / "auth.sqlite3"))
    monkeypatch.setattr(settings, "jwt_secret_key", "k" * 64)
    monkeypatch.setattr(settings, "jwt_algorithm", "HS256")
    with TestClient(create_app()) as test_client:
        yield test_client


def _protected_routes():
    for router in PROTECTED_ROUTERS:
        for route in router.routes:
            if isinstance(route, APIRoute):
                for method in sorted(route.methods):
                    path = re.sub(r"\{[^}]+\}", "1", route.path)
                    yield pytest.param(method, f"{API}{path}", id=f"{method} {route.path}")


@pytest.mark.parametrize(("method", "path"), list(_protected_routes()))
def test_every_feature_endpoint_rejects_anonymous_requests(client, method, path):
    response = client.request(method, path, json={})
    assert response.status_code == 401, f"{method} {path} -> {response.status_code}"


@pytest.mark.parametrize("path", [f"{API}/", f"{API}/health"])
def test_public_endpoints_stay_open(client, path):
    assert client.get(path).status_code == 200


def test_registration_requires_valid_email_and_strong_password(client):
    no_email = {"username": "no_email_user", "password": "Kisan2026x"}
    assert client.post(f"{API}/auth/register", json=no_email).status_code == 422

    bad_email = {**FARMER, "email": "not-an-email"}
    assert client.post(f"{API}/auth/register", json=bad_email).status_code == 422

    for weak in ("onlyletters", "12345678"):
        response = client.post(f"{API}/auth/register", json={**FARMER, "password": weak})
        assert response.status_code == 422, weak


def test_register_login_by_email_and_access_features(client):
    created = client.post(f"{API}/auth/register", json=FARMER)
    assert created.status_code == 201, created.text
    assert created.json()["email"] == "gate.farmer@example.com"  # normalised

    # Duplicate email (any case) is rejected with a clear message.
    dup = client.post(
        f"{API}/auth/register",
        json={"username": "other_user", "email": "GATE.FARMER@example.com", "password": "Kisan2026x"},
    )
    assert dup.status_code == 409
    assert "email" in dup.json()["error"]["message"].lower()

    for identifier in (FARMER["username"], FARMER["email"]):
        login = client.post(f"{API}/auth/login", json={"username": identifier, "password": FARMER["password"]})
        assert login.status_code == 200, identifier
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    me = client.get(f"{API}/auth/me", headers=headers)
    assert me.status_code == 200 and me.json()["email"] == "gate.farmer@example.com"

    payload = {"crop_name": "Wheat", "area_acres": 2}
    assert client.post(f"{API}/yield/predict", json=payload).status_code == 401
    assert client.post(f"{API}/yield/predict", json=payload, headers=headers).status_code == 200

    bad = client.post(f"{API}/auth/login", json={"username": FARMER["email"], "password": "Wrong2026x"})
    assert bad.status_code == 401


def test_legacy_users_table_gains_email_column(tmp_path, monkeypatch):
    db = tmp_path / "legacy.sqlite3"
    monkeypatch.setattr(get_settings(), "data_store_path", str(db))
    with sqlite3.connect(db) as conn:
        conn.execute(
            """CREATE TABLE users (
                id TEXT PRIMARY KEY,
                username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'farmer' CHECK (role IN ('farmer', 'buyer', 'admin')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"""
        )
        conn.execute("INSERT INTO users (id, username, password_hash) VALUES ('u1', 'old_farmer', 'x')")

    initialize_users_table()

    with sqlite3.connect(db) as conn:
        columns = {row[1] for row in conn.execute("PRAGMA table_info(users)")}
    assert "email" in columns
    legacy = get_user_by_login("old_farmer")
    assert legacy is not None and legacy["email"] is None
