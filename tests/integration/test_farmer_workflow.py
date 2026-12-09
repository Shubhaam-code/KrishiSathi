"""End-to-end API workflow tests using deterministic model-free fixtures."""
from fastapi.testclient import TestClient
from src.api.main import create_app

def test_farmer_advisory_workflow() -> None:
    client = TestClient(create_app())
    health = client.get("/api/v1/health")
    assert health.status_code == 200 and health.json()["success"]
    yield_result = client.post("/api/v1/yield/predict", json={"crop_name":"Wheat", "area_acres":2, "rainfall_mm":700, "temperature_c":27, "nitrogen_ppm":100, "phosphorus_ppm":45, "potassium_ppm":140})
    assert yield_result.status_code == 200
    assert yield_result.json()["data"]["total_predicted_quintals"] > 0
    fertilizer = client.post("/api/v1/fertilizer/recommend", json={"crop_name":"Wheat", "area_acres":2, "nitrogen_ppm":80, "phosphorus_ppm":35, "potassium_ppm":120})
    assert fertilizer.status_code == 200 and len(fertilizer.json()["data"]["dosages"]) == 3
    profit = client.post("/api/v1/profit/estimate", json={"crop_name":"Wheat", "area_acres":2, "expected_yield_quintals_per_acre":20, "market_price_per_quintal":2400, "seed_cost":2000, "fertilizer_cost":3000, "labor_cost":2500})
    assert profit.status_code == 200 and profit.json()["data"]["net_profit_inr"] > 0
    comparison = client.post("/api/v1/profit/compare", json={"crop_name":"Wheat", "area_acres":2, "yield_quintals_per_acre":20, "price_per_quintal_inr":2400, "costs":{"seed":2000,"fertilizer":3000,"labour":2500}})
    assert comparison.status_code == 200
    assert comparison.json()["data"]["traditional"]["profit_inr"] > 0

def test_invalid_farm_payload_returns_standard_validation_error() -> None:
    response = TestClient(create_app()).post("/api/v1/yield/predict", json={"crop_name":"Wheat", "area_acres":-2})
    assert response.status_code == 422
    assert response.json()["success"] is False
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
