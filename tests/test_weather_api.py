"""Tests for location-based weather integration and API endpoints."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from src.api.main import app
from src.core.exceptions import ConflictError, NotFoundError, ServiceUnavailableError
from src.integrations import weather_api as weather_module
from src.integrations.weather_api import WeatherApi


class FakeResponse:
    def __init__(self, payload, status_code: int = 200) -> None:
        self.payload = payload
        self.status_code = status_code

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            import httpx
            request = httpx.Request("GET", "https://weather.example")
            response = httpx.Response(self.status_code, request=request)
            raise httpx.HTTPStatusError("upstream error", request=request, response=response)

    def json(self):
        return self.payload


def install_fake_client(monkeypatch, responses):
    calls = []

    class FakeAsyncClient:
        def __init__(self, **_kwargs) -> None:
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args) -> None:
            pass

        async def get(self, url, params):
            calls.append((url, params))
            response = responses.pop(0)
            return response

    monkeypatch.setattr(weather_module.httpx, "AsyncClient", FakeAsyncClient)
    return calls


def setup_settings(monkeypatch, api_key: str | None = "test-key") -> None:
    monkeypatch.setattr(weather_module, "get_settings", lambda: SimpleNamespace(
        openweathermap_api_key=api_key,
        openweathermap_api_url="https://weather.example",
        weather_cache_ttl_seconds=600,
    ))


def test_current_weather_geocodes_city_normalizes_and_caches(monkeypatch) -> None:
    setup_settings(monkeypatch)
    calls = install_fake_client(monkeypatch, [
        FakeResponse([{"name": "Bhopal", "lat": 23.26, "lon": 77.41, "country": "IN"}]),
        FakeResponse({
            "name": "Bhopal", "coord": {"lat": 23.26, "lon": 77.41}, "dt": 1765238400,
            "sys": {"country": "IN"}, "main": {"temp": 28.5, "feels_like": 29, "humidity": 40},
            "weather": [{"main": "Clear", "description": "clear sky", "icon": "01d"}],
            "wind": {"speed": 2.4, "deg": 90}, "rain": {"1h": 0.2},
        }),
    ])
    service = WeatherApi()

    first = asyncio.run(service.current(location="Bhopal", country="IN"))
    second = asyncio.run(service.current(location="Bhopal", country="IN"))

    assert first["temperature_c"] == 28.5
    assert first["rain_1h_mm"] == 0.2
    assert first["condition"] == "Clear"
    assert second == first
    assert len(calls) == 2
    assert calls[0][0].endswith("/geo/1.0/direct")
    assert calls[1][0].endswith("/data/2.5/weather")
    assert calls[1][1]["units"] == "metric"


def test_forecast_uses_coordinates_and_returns_five_day_intervals(monkeypatch) -> None:
    setup_settings(monkeypatch)
    forecast_rows = [
        {"dt": 1765238400 + index * 10800, "main": {"temp": 20 + index % 7,
         "temp_min": 1, "temp_max": 60, "humidity": 60},
         "weather": [{"main": "Rain", "description": "light rain"}],
         "rain": {"3h": 1.2}, "wind": {"speed": 3}}
        for index in range(40)
    ]
    calls = install_fake_client(monkeypatch, [FakeResponse({"list": forecast_rows,
        "city": {"name": "Bhopal", "country": "IN", "coord": {"lat": 23.26, "lon": 77.41}}})])
    service = WeatherApi()

    result = asyncio.run(service.forecast(lat=23.26, lon=77.41))

    assert result["location"] == "Bhopal"
    assert len(result["forecast"]) == 40
    assert result["forecast"][0]["rain_3h_mm"] == 1.2
    first_day = result["daily"][0]
    first_day_points = [item for item in result["forecast"]
                        if item["local_date"] == first_day["date"]]
    assert first_day["minimum_temperature_c"] == min(
        item["temperature_c"] for item in first_day_points
    )
    assert first_day["maximum_temperature_c"] == max(
        item["temperature_c"] for item in first_day_points
    )
    assert first_day["minimum_temperature_c"] > 1
    assert first_day["maximum_temperature_c"] < 60
    assert calls[0][0].endswith("/data/2.5/forecast")
    assert len(calls) == 1  # Coordinates skip geocoding.


def test_weather_errors_for_missing_api_key_and_unknown_location(monkeypatch) -> None:
    setup_settings(monkeypatch, api_key=None)
    service = WeatherApi()
    with pytest.raises(ServiceUnavailableError, match="OPENWEATHERMAP_API_KEY"):
        asyncio.run(service.current(lat=23.26, lon=77.41))

    setup_settings(monkeypatch)
    install_fake_client(monkeypatch, [FakeResponse([])])
    with pytest.raises(NotFoundError, match="No matching location"):
        asyncio.run(WeatherApi().current(location="Nowhere"))


def test_geocoder_rejects_multiple_same_state_locations(monkeypatch) -> None:
    setup_settings(monkeypatch)
    candidates = [
        {"name": "Rampur", "state": "Uttar Pradesh", "country": "IN", "lat": 28.8, "lon": 79.0},
        {"name": "Rampur", "state": "Uttar Pradesh", "country": "IN", "lat": 27.2, "lon": 79.5},
    ]
    install_fake_client(monkeypatch, [FakeResponse(candidates)])

    with pytest.raises(ConflictError, match="Multiple locations matched"):
        asyncio.run(WeatherApi().current(
            location="Rampur", state="Uttar Pradesh", country="IN"
        ))


def test_weather_routes_validate_location_and_return_current_data(monkeypatch) -> None:
    async def fake_current(location=None, lat=None, lon=None, country=None, state=None):
        return {"location": "Bhopal", "country": "IN", "latitude": 23.26,
                "longitude": 77.41, "observed_at": 1765238400, "temperature_c": 28.5,
                "condition": "Clear", "description": "clear sky"}

    monkeypatch.setattr(weather_module.weather_api, "current", fake_current)
    client = TestClient(app)
    ok = client.get("/api/v1/weather/current", params={"location": "Bhopal", "country": "in"})
    assert ok.status_code == 200
    assert ok.json()["temperature_c"] == 28.5

    invalid = client.get("/api/v1/weather/current", params={"location": "Bhopal", "lat": 23.26})
    assert invalid.status_code == 400
    assert "lat and lon" in invalid.json()["error"]["message"]


def test_weather_route_maps_provider_failure(monkeypatch) -> None:
    async def failed_current(*_args, **_kwargs):
        raise ServiceUnavailableError("Weather provider could not be reached.")

    monkeypatch.setattr(weather_module.weather_api, "current", failed_current)
    response = TestClient(app).get("/api/v1/weather/current", params={"lat": 23.26, "lon": 77.41})
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "SERVICE_UNAVAILABLE"
