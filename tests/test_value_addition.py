"""Integration tests for authenticated value addition recommendations."""

from __future__ import annotations

import asyncio
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.api.main import app
from src.core.config import get_settings
from src.database import get_db_session
from src.models import Base, CropProductOption
from src.modules.market_intelligence.repository import MarketPriceRepository
from src.modules.market_intelligence.schemas import MarketPriceCreate
from src.modules.value_addition.schemas import ValueAdditionRecommendationRequest


@pytest.fixture
def value_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "data_store_path", str(tmp_path / "auth.sqlite3"))
    monkeypatch.setattr(settings, "jwt_secret_key", "v" * 64)
    monkeypatch.setattr(settings, "jwt_algorithm", "HS256")
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'domain.sqlite3'}")
    factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async def create_tables() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        async with factory() as session:
            session.add_all(
                [
                    CropProductOption(
                        crop_name="Wheat", product_name="Wheat flour", processing_method="Milling",
                        method_description="Mill and sieve wheat into flour.", output_yield_pct=90,
                        processing_cost_per_quintal_inr=550, equipment_cost_inr=250000,
                        indicative_price_per_quintal_inr=4200, market_opportunity="Staple food demand.",
                        estimate_basis="Illustrative planning estimate only.",
                    ),
                    CropProductOption(
                        crop_name="Wheat", product_name="Wheat semolina", processing_method="Milling and grading",
                        method_description="Mill and grade the coarse wheat fraction.", output_yield_pct=78,
                        processing_cost_per_quintal_inr=700, equipment_cost_inr=300000,
                        indicative_price_per_quintal_inr=5000, market_opportunity="Bakery demand.",
                        estimate_basis="Illustrative planning estimate only.",
                    ),
                    CropProductOption(
                        crop_name="Tomato", product_name="Tomato puree", processing_method="Pulping",
                        method_description="Wash, pulp and pasteurize tomatoes.", output_yield_pct=72,
                        processing_cost_per_quintal_inr=1500, equipment_cost_inr=500000,
                        indicative_price_per_quintal_inr=6500, market_opportunity="Food service demand.",
                        estimate_basis="Illustrative planning estimate only.",
                    ),
                    CropProductOption(
                        crop_name="Tomato", product_name="Dried tomato", processing_method="Drying",
                        method_description="Slice and dry sorted tomatoes.", output_yield_pct=12,
                        processing_cost_per_quintal_inr=3000, equipment_cost_inr=180000,
                        indicative_price_per_quintal_inr=32000, market_opportunity="Ingredient demand.",
                        estimate_basis="Illustrative planning estimate only.",
                    ),
                ]
            )
            await session.commit()

    asyncio.run(create_tables())

    async def override_session():
        async with factory() as session:
            yield session

    app.dependency_overrides[get_db_session] = override_session
    try:
        with TestClient(app) as client:
            yield client, factory
    finally:
        app.dependency_overrides.pop(get_db_session, None)
        asyncio.run(engine.dispose())


def farmer_headers(client: TestClient, username: str = "value_farmer") -> dict[str, str]:
    password = "StrongFarmerPass123"
    registered = client.post("/api/v1/auth/register", json={"username": username, "email": f"{username}@example.com", "password": password})
    assert registered.status_code == 201, registered.text
    logged_in = client.post("/api/v1/auth/login", json={"username": username, "password": password})
    assert logged_in.status_code == 200, logged_in.text
    return {"Authorization": f"Bearer {logged_in.json()['access_token']}"}


def test_product_catalog_and_farmer_authorization(value_client) -> None:
    client, _ = value_client
    assert client.get("/api/v1/value-addition/products").status_code == 401
    headers = farmer_headers(client)
    catalog = client.get("/api/v1/value-addition/products?crop_name=wHeAt", headers=headers)
    assert catalog.status_code == 200, catalog.text
    assert {row["product_name"] for row in catalog.json()["data"]} == {"Wheat flour", "Wheat semolina"}
    assert all(row["method_description"] for row in catalog.json()["data"])


def test_recommendations_rank_using_latest_local_market_prices(value_client) -> None:
    client, _ = value_client
    headers = farmer_headers(client)
    repository = MarketPriceRepository()
    for day, price in (
        (date(2026, 12, 9), 4200),
        (date(2026, 12, 10), 4600),
        (date(2026, 12, 10), 4800),
    ):
        repository.create(
            MarketPriceCreate(
                crop="Wheat flour", mandi=f"Bhopal {price}", district="Bhopal",
                state="Madhya Pradesh", market_date=day,
                min_price=price - 200, max_price=price + 200,
                modal_price=price, source="test",
            )
        )
    response = client.post(
        "/api/v1/value-addition/recommendations",
        headers=headers,
        json={
            "crop_name": "Wheat", "quantity_quintals": 10,
            "raw_crop_price_per_quintal_inr": 2500,
            "state": "Madhya Pradesh", "district": "Bhopal",
        },
    )
    assert response.status_code == 200, response.text
    rows = response.json()["data"]
    assert len(rows) == 2
    flour = next(row for row in rows if row["product_name"] == "Wheat flour")
    assert flour["market_price_source"] == "market_observation"
    assert flour["product_market_price_per_quintal_inr"] == 4700
    assert flour["market_price_date"] == "2026-12-10"
    assert "Illustrative planning estimate" in flour["estimate_basis"]
    assert rows[0]["additional_profit_vs_raw_sale_inr"] >= rows[1]["additional_profit_vs_raw_sale_inr"]
    assert rows[0]["rank"] == 1
    assert rows[1]["rank"] == 2


def test_cost_analysis_accepts_cost_overrides_and_uses_correct_break_even(value_client) -> None:
    client, _ = value_client
    headers = farmer_headers(client)
    response = client.post(
        "/api/v1/value-addition/cost-analysis",
        headers=headers,
        json={
            "crop_name": "Wheat", "product_name": "Wheat flour",
            "quantity_quintals": 10, "raw_crop_price_per_quintal_inr": 2500,
            "sale_price_per_quintal_inr": 5000,
            "processing_cost_per_quintal_inr": 400, "equipment_cost_inr": 0,
        },
    )
    assert response.status_code == 200, response.text
    result = response.json()["data"]
    assert result["output_quintals"] == 9
    assert result["raw_crop_value_inr"] == 25000
    assert result["processing_cost_inr"] == 4000
    assert result["expected_revenue_inr"] == 45000
    assert result["additional_profit_vs_raw_sale_inr"] == 16000
    assert result["break_even_product_price_per_quintal_inr"] == pytest.approx(3222.22, abs=0.01)
    assert result["return_on_investment_pct"] == pytest.approx(55.17, abs=0.01)
    assert result["market_price_source"] == "user_input"


def test_opportunity_endpoint_and_invalid_inputs(value_client) -> None:
    client, _ = value_client
    headers = farmer_headers(client)
    repository = MarketPriceRepository()
    for mandi, price in (("Bhopal A", 8000), ("Bhopal B", 10000)):
        repository.create(
            MarketPriceCreate(
                crop="Tomato puree", mandi=mandi, district="Bhopal",
                state="Madhya Pradesh", market_date=date(2026, 12, 10),
                min_price=price - 500, max_price=price + 500,
                modal_price=price, source="test",
            )
        )
    opportunities = client.get(
        "/api/v1/value-addition/opportunities?crop_name=Tomato&state=Madhya%20Pradesh",
        headers=headers,
    )
    assert opportunities.status_code == 200
    assert len(opportunities.json()["data"]) == 2
    puree = next(item for item in opportunities.json()["data"] if item["product_name"] == "Tomato puree")
    dried = next(item for item in opportunities.json()["data"] if item["product_name"] == "Dried tomato")
    assert puree["observed_price_per_quintal_inr"] == 9000
    assert puree["observed_price_date"] == "2026-12-10"
    assert puree["observation_mandi"] == "Bhopal A, Bhopal B"
    assert dried["observed_price_per_quintal_inr"] is None

    invalid = client.post(
        "/api/v1/value-addition/recommendations",
        headers=headers,
        json={"crop_name": "Unknown crop", "quantity_quintals": 10, "raw_crop_price_per_quintal_inr": 2000},
    )
    assert invalid.status_code == 404
    blank = client.post(
        "/api/v1/value-addition/recommendations",
        headers=headers,
        json={"crop_name": "   ", "quantity_quintals": 10, "raw_crop_price_per_quintal_inr": 2000},
    )
    assert blank.status_code == 422

    excessive_price = client.post(
        "/api/v1/value-addition/recommendations",
        headers=headers,
        json={
            "crop_name": "Wheat", "quantity_quintals": 10,
            "raw_crop_price_per_quintal_inr": 10_000_001,
        },
    )
    assert excessive_price.status_code == 422
    with pytest.raises(ValidationError):
        ValueAdditionRecommendationRequest(
            crop_name="Wheat", quantity_quintals=10,
            raw_crop_price_per_quintal_inr=float("inf"),
        )


def test_all_value_addition_routes_require_farmer_authentication(value_client) -> None:
    client, _ = value_client
    paths = [
        ("GET", "/api/v1/value-addition/products"),
        ("GET", "/api/v1/value-addition/opportunities?crop_name=Wheat"),
        ("POST", "/api/v1/value-addition/recommendations"),
        ("POST", "/api/v1/value-addition/cost-analysis"),
    ]
    for method, path in paths:
        response = client.request(method, path, json={} if method == "POST" else None)
        assert response.status_code == 401, f"{method} {path}: {response.text}"


def test_non_farmer_cannot_access_value_addition_apis(value_client) -> None:
    client, _ = value_client
    password = "StrongBuyerPass123"
    created = client.post(
        "/api/v1/auth/register/buyer",
        json={
            "username": "value_buyer", "password": password,
            "full_name": "Value Buyer", "email": "valuebuyer@example.com",
            "phone": "+919900000111", "state": "Madhya Pradesh", "district": "Bhopal",
        },
    )
    assert created.status_code == 201, created.text
    logged_in = client.post("/api/v1/auth/login", json={"username": "value_buyer", "password": password})
    headers = {"Authorization": f"Bearer {logged_in.json()['access_token']}"}
    response = client.get("/api/v1/value-addition/products", headers=headers)
    assert response.status_code == 403
