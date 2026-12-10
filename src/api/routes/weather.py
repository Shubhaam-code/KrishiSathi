"""Location-based weather endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Query
from pydantic import BaseModel, Field, model_validator

from src.core.exceptions import BadRequestError
from src.integrations.weather_api import weather_api

router = APIRouter(prefix="/weather", tags=["Weather"])


class WeatherLocation(BaseModel):
    """A city query or a latitude/longitude pair, optionally restricted by country."""

    location: str | None = Field(default=None, min_length=1, max_length=120)
    state: str | None = Field(default=None, min_length=1, max_length=120)
    lat: float | None = Field(default=None, ge=-90, le=90)
    lon: float | None = Field(default=None, ge=-180, le=180)
    country: str | None = Field(default=None, min_length=2, max_length=2)

    @model_validator(mode="after")
    def validate_location(self) -> WeatherLocation:
        has_coordinates = self.lat is not None and self.lon is not None
        has_city = bool(self.location and self.location.strip())
        if (self.lat is None) != (self.lon is None):
            raise ValueError("lat and lon must be provided together")
        if has_coordinates == has_city:
            raise ValueError("provide either location or both lat and lon")
        if self.country:
            self.country = self.country.upper()
        elif has_city:
            # The app is aimed at Indian farmers, so city queries default to India.
            self.country = "IN"
        return self


class WeatherCurrentResponse(BaseModel):
    location: str
    country: str
    state: str | None = None
    latitude: float
    longitude: float
    observed_at: int
    local_time: str | None = None
    timezone: str = "UTC"
    temperature_c: float
    feels_like_c: float | None = None
    temperature_min_c: float | None = None
    temperature_max_c: float | None = None
    humidity_percent: int | None = None
    pressure_hpa: int | None = None
    wind_speed_mps: float | None = None
    wind_direction_degrees: int | None = None
    cloudiness_percent: int | None = None
    rain_1h_mm: float = 0
    condition: str
    description: str
    icon: str | None = None


class ForecastEntry(BaseModel):
    forecast_at: int
    local_time: str
    local_date: str
    temperature_c: float | None = None
    temperature_min_c: float | None = None
    temperature_max_c: float | None = None
    humidity_percent: int | None = None
    wind_speed_mps: float | None = None
    rain_3h_mm: float = 0
    snow_3h_mm: float = 0
    precipitation_probability_percent: int = Field(ge=0, le=100)
    condition: str
    description: str
    icon: str | None = None


class FarmWeatherAdvisory(BaseModel):
    type: str
    message: str


class DailyWeatherSummary(BaseModel):
    date: str
    minimum_temperature_c: float
    maximum_temperature_c: float
    rain_total_mm: float
    peak_precipitation_probability_percent: int
    maximum_wind_speed_mps: float
    condition: str
    description: str
    advisories: list[FarmWeatherAdvisory]


class WeatherForecastResponse(BaseModel):
    location: str
    country: str
    state: str | None = None
    timezone: str
    latitude: float
    longitude: float
    forecast: list[ForecastEntry]
    daily: list[DailyWeatherSummary]


def _validated_location(location: str | None, lat: float | None, lon: float | None,
                        country: str | None, state: str | None) -> WeatherLocation:
    try:
        return WeatherLocation(location=location, state=state, lat=lat, lon=lon, country=country)
    except ValueError as exc:
        raise BadRequestError(str(exc)) from exc


@router.get("/current", response_model=WeatherCurrentResponse,
            summary="Get current weather for a location")
async def current_weather(
    location: str | None = Query(default=None, min_length=1, max_length=120),
    lat: float | None = Query(default=None, ge=-90, le=90),
    lon: float | None = Query(default=None, ge=-180, le=180),
    country: str | None = Query(default=None, min_length=2, max_length=2),
    state: str | None = Query(default=None, min_length=1, max_length=120),
) -> dict:
    place = _validated_location(location, lat, lon, country, state)
    return await weather_api.current(
        location=place.location, lat=place.lat, lon=place.lon,
        country=place.country, state=place.state,
    )


@router.get("/forecast", response_model=WeatherForecastResponse,
            summary="Get a five-day weather forecast for a location")
async def weather_forecast(
    location: str | None = Query(default=None, min_length=1, max_length=120),
    lat: float | None = Query(default=None, ge=-90, le=90),
    lon: float | None = Query(default=None, ge=-180, le=180),
    country: str | None = Query(default=None, min_length=2, max_length=2),
    state: str | None = Query(default=None, min_length=1, max_length=120),
) -> dict:
    place = _validated_location(location, lat, lon, country, state)
    return await weather_api.forecast(
        location=place.location, lat=place.lat, lon=place.lon,
        country=place.country, state=place.state,
    )
