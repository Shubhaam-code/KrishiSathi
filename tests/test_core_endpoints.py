"""Tests for core REST API v1 endpoints (Issue #25)."""

from __future__ import annotations

import asyncio
import io
from pathlib import Path
from typing import AsyncIterator

from fastapi.testclient import TestClient

from src.api.main import create_app
from src.api.routes.disease import get_disease_detector
from src.database import DatabaseManager, get_db_session
from src.database.seed import run_seed


def _build_seeded_client(tmp_path: Path) -> tuple[TestClient, DatabaseManager]:
    db_url = f"sqlite+aiosqlite:///{tmp_path / 'endpoints_test.db'}"
    asyncio.run(run_seed(db_url))

    manager = DatabaseManager(database_url=db_url)
    test_app = create_app()

    async def _override_session() -> AsyncIterator:
        async for session in manager.get_session():
            yield session

    test_app.dependency_overrides[get_db_session] = _override_session
    return TestClient(test_app), manager


def test_disease_detect_endpoint_validation_and_mocked_inference(tmp_path: Path) -> None:
    """Disease detection validates image bytes and delegates to detector dependency."""
    client, manager = _build_seeded_client(tmp_path)
    try:
        empty_resp = client.post(
            "/api/v1/disease/detect",
            files={"file": ("empty.png", io.BytesIO(b""), "image/png")},
        )
        assert empty_resp.status_code == 400
        assert empty_resp.json()["error"]["code"] == "BAD_REQUEST"

        bad_resp = client.post(
            "/api/v1/disease/detect",
            files={"file": ("bad.txt", io.BytesIO(b"plain-text"), "text/plain")},
        )
        assert bad_resp.status_code == 400

        def _fake_detector(
            _raw: bytes, top_k: int, _gradcam: bool, language: str
        ) -> dict:
            return {
                "predicted_class": "Tomato___Early_blight",
                "confidence": 0.96,
                "is_uncertain": False,
                "top_k": [{"class": "Tomato___Early_blight", "confidence": 0.96}][:top_k],
                "advisory": {"language": language, "actions": ["Remove affected leaves."]},
                "gradcam_base64": None,
            }

        client.app.dependency_overrides[get_disease_detector] = lambda: _fake_detector
        valid_png = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
        ok_resp = client.post(
            "/api/v1/disease/detect?top_k=1&language=hi",
            files={"file": ("leaf.png", io.BytesIO(valid_png), "image/png")},
        )
        assert ok_resp.status_code == 200
        data = ok_resp.json()["data"]
        assert data["predicted_class"] == "Tomato___Early_blight"
        assert data["advisory"]["language"] == "hi"
    finally:
        asyncio.run(manager.dispose())


def test_yield_fertilizer_and_profit_endpoints(tmp_path: Path) -> None:
    """Yield prediction, fertilizer advice, and profit estimation return validated outputs."""
    client, manager = _build_seeded_client(tmp_path)
    try:
        yield_resp = client.post(
            "/api/v1/yield/predict",
            json={
                "crop_name": "Wheat",
                "area_acres": 4.0,
                "season": "rabi",
                "rainfall_mm": 500.0,
                "nitrogen_ppm": 90.0,
                "phosphorus_ppm": 40.0,
                "potassium_ppm": 150.0,
                "irrigation_available": True,
            },
        )
        assert yield_resp.status_code == 200
        y_data = yield_resp.json()["data"]
        assert y_data["total_predicted_quintals"] > 0

        fert_resp = client.post(
            "/api/v1/fertilizer/recommend",
            json={
                "crop_name": "Wheat",
                "area_acres": 2.0,
                "soil_ph": 5.5,
                "nitrogen_ppm": 60.0,
                "phosphorus_ppm": 30.0,
                "potassium_ppm": 100.0,
                "language": "hi",
            },
        )
        assert fert_resp.status_code == 200
        f_data = fert_resp.json()["data"]
        assert f_data["language"] == "hi"
        assert len(f_data["dosages"]) == 3

        profit_resp = client.post(
            "/api/v1/profit/estimate",
            json={
                "crop_name": "Wheat",
                "area_acres": 3.0,
                "expected_yield_quintals_per_acre": 20.0,
                "market_price_per_quintal": 2400.0,
                "seed_cost": 4500.0,
                "fertilizer_cost": 6000.0,
                "irrigation_cost": 3000.0,
                "labor_cost": 9000.0,
            },
        )
        assert profit_resp.status_code == 200
        p_data = profit_resp.json()["data"]
        assert p_data["gross_revenue_inr"] == 144000.0
        assert p_data["total_cost_inr"] == 22500.0
        assert p_data["net_profit_inr"] == 121500.0
    finally:
        asyncio.run(manager.dispose())


def test_irrigation_and_market_prices_db_endpoints(tmp_path: Path) -> None:
    """Irrigation status and market prices query seeded DB records cleanly."""
    client, manager = _build_seeded_client(tmp_path)
    try:
        irr_direct = client.get(
            "/api/v1/irrigation/status?crop_name=Wheat&soil_moisture=20&temperature_c=35"
        )
        assert irr_direct.status_code == 200
        assert irr_direct.json()["data"]["urgency"] == "high"
        assert irr_direct.json()["data"]["irrigate_now"] is True

        irr_farm = client.get("/api/v1/irrigation/status?crop_name=Wheat&farm_id=1")
        assert irr_farm.status_code == 200
        assert irr_farm.json()["data"]["soil_moisture_pct"] == 38.5

        irr_missing_farm = client.get("/api/v1/irrigation/status?farm_id=999")
        assert irr_missing_farm.status_code == 404
        assert irr_missing_farm.json()["error"]["code"] == "NOT_FOUND"

        market_all = client.get("/api/v1/market/summary")
        assert market_all.status_code == 200
        assert market_all.json()["data"]["count"] == 3

        market_filtered = client.get("/api/v1/market/summary?crop_name=Wheat&state=Madhya")
        assert market_filtered.status_code == 200
        m_data = market_filtered.json()["data"]
        assert m_data["count"] == 1
        assert m_data["prices"][0]["mandi_name"] == "Bhopal Krishi Upaj Mandi"
    finally:
        asyncio.run(manager.dispose())
