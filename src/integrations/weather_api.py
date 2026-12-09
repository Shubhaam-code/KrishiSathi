"""OpenWeatherMap geocoding, current conditions, forecast, and in-memory cache."""

from __future__ import annotations

import time
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any

import httpx

from src.core.config import get_settings
from src.core.exceptions import ConflictError, NotFoundError, ServiceUnavailableError


class WeatherApi:
    """Fetch and briefly cache weather data from OpenWeatherMap."""

    def __init__(self) -> None:
        self._cache: dict[str, tuple[float, Any]] = {}

    @staticmethod
    def _cache_key(kind: str, location: str | None, lat: float | None, lon: float | None,
                   country: str | None, state: str | None = None) -> str:
        if lat is not None and lon is not None:
            place = f"{lat:.4f},{lon:.4f}"
        else:
            place = ",".join(
                part.strip().casefold() for part in (location, state, country) if part
            )
        return f"{kind}:{place}"

    def _get_cached(self, key: str) -> Any | None:
        entry = self._cache.get(key)
        if entry is None:
            return None
        expires_at, value = entry
        if time.monotonic() >= expires_at:
            self._cache.pop(key, None)
            return None
        return value

    def _set_cached(self, key: str, value: Any) -> None:
        ttl = get_settings().weather_cache_ttl_seconds
        self._cache[key] = (time.monotonic() + ttl, value)
        if len(self._cache) > 512:
            expired = [item for item, (expires_at, _) in self._cache.items()
                       if time.monotonic() >= expires_at]
            for item in expired:
                self._cache.pop(item, None)
            if len(self._cache) > 512:
                self._cache.pop(next(iter(self._cache)))

    async def _get_json(self, client: httpx.AsyncClient, url: str,
                        params: dict[str, Any]) -> Any:
        try:
            response = await client.get(url, params=params)
        except httpx.HTTPError as exc:
            raise ServiceUnavailableError("Weather provider could not be reached.") from exc
        if response.status_code == 404:
            raise NotFoundError("Weather data was not found for this location.")
        if response.status_code in (401, 403):
            raise ServiceUnavailableError("Weather provider rejected the API key.")
        try:
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise ServiceUnavailableError(
                "Weather provider returned an error.", details={"status_code": response.status_code}
            ) from exc
        try:
            return response.json()
        except (ValueError, TypeError) as exc:
            raise ServiceUnavailableError("Weather provider returned invalid JSON.") from exc

    async def _resolve_location(
        self, client: httpx.AsyncClient, location: str | None, lat: float | None,
        lon: float | None, country: str | None, state: str | None, api_key: str,
        base_url: str,
    ) -> dict[str, Any]:
        if lat is not None and lon is not None:
            return {"name": location or "Coordinates", "state": state or "",
                    "lat": lat, "lon": lon, "country": country or ""}
        query = ",".join(part.strip() for part in (location, state, country) if part)
        cache_key = self._cache_key("geocode", location, None, None, country, state)
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached
        payload = await self._get_json(
            client, f"{base_url}/geo/1.0/direct",
            {"q": query, "limit": 5, "appid": api_key},
        )
        if not isinstance(payload, list) or not payload:
            raise NotFoundError("No matching location was found.")
        candidates = [result for result in payload if isinstance(result, dict)]
        requested_name = " ".join((location or "").casefold().split())

        def location_names(result: dict[str, Any]) -> list[str]:
            local_names = result.get("local_names")
            names = [result.get("name", "")]
            if isinstance(local_names, dict):
                names.extend(value for value in local_names.values() if isinstance(value, str))
            return [" ".join(name.casefold().split()) for name in names if name]

        exact_matches = [item for item in candidates
                         if requested_name in location_names(item)]
        if exact_matches:
            candidates = exact_matches
        else:
            def name_matches(result: dict[str, Any]) -> bool:
                normalized_names = location_names(result)
                return any(requested_name in name or name in requested_name
                           for name in normalized_names)

            candidates = [item for item in candidates if name_matches(item)]
        if not candidates:
            raise NotFoundError(
                f"No exact match for location '{location}' was found. "
                "Try adding the state or use latitude/longitude."
            )
        if country:
            candidates = [item for item in candidates
                          if str(item.get("country", "")).casefold() == country.casefold()]
        if state:
            state_matches = [item for item in candidates
                             if str(item.get("state", "")).strip().casefold() == state.strip().casefold()]
            if not state_matches:
                raise NotFoundError("No matching location was found in the requested state.")
            candidates = state_matches
        if not candidates:
            raise NotFoundError("No matching location was found for the requested country.")
        unique_candidates = {
            (str(item.get("name", "")).casefold(), str(item.get("state", "")).casefold(),
             str(item.get("country", "")).casefold(), str(item.get("lat")),
             str(item.get("lon"))): item
            for item in candidates
        }
        if len(unique_candidates) > 1:
            options = [
                {"name": item.get("name"), "state": item.get("state"),
                 "country": item.get("country"), "latitude": item.get("lat"),
                 "longitude": item.get("lon")}
                for item in unique_candidates.values()
            ]
            raise ConflictError(
                "Multiple locations matched. Add a more specific location or use coordinates.",
                details={"candidates": options},
            )
        result = next(iter(unique_candidates.values()))
        if not isinstance(result, dict) or "lat" not in result or "lon" not in result:
            raise ServiceUnavailableError("Weather provider returned invalid location data.")
        resolved = {"name": result.get("name", location), "state": result.get("state", state or ""),
                    "lat": result["lat"], "lon": result["lon"],
                    "country": result.get("country", country or "")}
        self._set_cached(cache_key, resolved)
        return resolved

    async def _fetch(self, kind: str, location: str | None = None, lat: float | None = None,
                     lon: float | None = None, country: str | None = None,
                     state: str | None = None) -> dict[str, Any]:
        settings = get_settings()
        api_key = (settings.openweathermap_api_key or "").strip()
        if not api_key:
            raise ServiceUnavailableError(
                "Weather API is not configured. Set OPENWEATHERMAP_API_KEY."
            )
        base_url = settings.openweathermap_api_url.rstrip("/")
        cache_key = self._cache_key(kind, location, lat, lon, country, state)
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        async with httpx.AsyncClient(timeout=10) as client:
            place = await self._resolve_location(
                client, location, lat, lon, country, state, api_key, base_url
            )
            endpoint = "weather" if kind == "current" else "forecast"
            payload = await self._get_json(
                client, f"{base_url}/data/2.5/{endpoint}",
                {"lat": place["lat"], "lon": place["lon"], "appid": api_key,
                 "units": "metric"},
            )
        if not isinstance(payload, dict):
            raise ServiceUnavailableError("Weather provider returned an invalid response.")
        result = self._normalize_current(payload, place) if kind == "current" else self._normalize_forecast(payload, place)
        self._set_cached(cache_key, result)
        return result

    @staticmethod
    def _weather_summary(payload: dict[str, Any]) -> dict[str, Any]:
        weather = payload.get("weather") or [{}]
        first = weather[0] if isinstance(weather, list) and weather and isinstance(weather[0], dict) else {}
        return {"condition": first.get("main", "Unknown"),
                "description": first.get("description", ""), "icon": first.get("icon")}

    @staticmethod
    def _timezone_name(country: str, offset_seconds: int) -> str:
        if country.casefold() == "in" and offset_seconds == 19800:
            return "Asia/Kolkata"
        sign = "+" if offset_seconds >= 0 else "-"
        absolute_offset = abs(offset_seconds)
        hours, remainder = divmod(absolute_offset, 3600)
        minutes = remainder // 60
        return f"UTC{sign}{hours:02d}:{minutes:02d}"

    @classmethod
    def _normalize_current(cls, payload: dict[str, Any], place: dict[str, Any]) -> dict[str, Any]:
        if payload.get("dt") is None:
            raise ServiceUnavailableError("Weather provider returned incomplete current conditions.")
        main = payload.get("main") or {}
        wind = payload.get("wind") or {}
        coords = payload.get("coord") or {}
        timezone_offset = int(payload.get("timezone", 19800 if place.get("country") == "IN" else 0))
        local_time = datetime.fromtimestamp(
            int(payload["dt"]), tz=timezone.utc
        ).astimezone(timezone(timedelta(seconds=timezone_offset)))
        if not isinstance(main, dict) or "temp" not in main:
            raise ServiceUnavailableError("Weather provider returned incomplete current conditions.")
        return {
            "location": payload.get("name") or place["name"],
            "country": (payload.get("sys") or {}).get("country", place["country"]),
            "state": place.get("state") or None,
            "timezone": cls._timezone_name(
                (payload.get("sys") or {}).get("country", place.get("country", "")), timezone_offset
            ),
            "local_time": local_time.isoformat(),
            "latitude": coords.get("lat", place["lat"]), "longitude": coords.get("lon", place["lon"]),
            "observed_at": payload.get("dt"), "temperature_c": main.get("temp"),
            "feels_like_c": main.get("feels_like"), "temperature_min_c": main.get("temp_min"),
            "temperature_max_c": main.get("temp_max"), "humidity_percent": main.get("humidity"),
            "pressure_hpa": main.get("pressure"), "wind_speed_mps": wind.get("speed"),
            "wind_direction_degrees": wind.get("deg"), "cloudiness_percent": (payload.get("clouds") or {}).get("all"),
            "rain_1h_mm": (payload.get("rain") or {}).get("1h", 0),
            **cls._weather_summary(payload),
        }

    @classmethod
    def _normalize_forecast(cls, payload: dict[str, Any], place: dict[str, Any]) -> dict[str, Any]:
        rows = payload.get("list")
        if not isinstance(rows, list):
            raise ServiceUnavailableError("Weather provider returned an invalid forecast.")
        city = payload.get("city") or {}
        forecast_country = city.get("country", place.get("country", ""))
        timezone_offset = int(city.get("timezone", 19800 if forecast_country == "IN" else 0))
        tz = timezone(timedelta(seconds=timezone_offset))
        timezone_name = cls._timezone_name(forecast_country, timezone_offset)
        forecast = []
        for row in rows:
            if not isinstance(row, dict):
                continue
            main = row.get("main") or {}
            wind = row.get("wind") or {}
            if "dt" not in row or not isinstance(main, dict):
                continue
            local_dt = datetime.fromtimestamp(int(row["dt"]), tz=timezone.utc).astimezone(tz)
            forecast.append({
                "forecast_at": row["dt"], "temperature_c": main.get("temp"),
                "local_time": local_dt.isoformat(), "local_date": local_dt.date().isoformat(),
                "temperature_min_c": main.get("temp_min"), "temperature_max_c": main.get("temp_max"),
                "humidity_percent": main.get("humidity"), "wind_speed_mps": wind.get("speed"),
                "rain_3h_mm": (row.get("rain") or {}).get("3h", 0),
                "snow_3h_mm": (row.get("snow") or {}).get("3h", 0),
                "precipitation_probability_percent": round(float(row.get("pop", 0) or 0) * 100),
                **cls._weather_summary(row),
            })
        if not forecast:
            raise ServiceUnavailableError("Weather provider returned no usable forecast entries.")
        by_day: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for item in forecast:
            by_day[item["local_date"]].append(item)
        daily = []
        for forecast_date, items in sorted(by_day.items()):
            temperatures = [item["temperature_c"] for item in items
                            if item["temperature_c"] is not None]
            if not temperatures:
                raise ServiceUnavailableError(
                    "Weather provider returned a day without usable temperatures."
                )
            descriptions = Counter(item["description"] for item in items if item["description"])
            max_rain_probability = max(item["precipitation_probability_percent"] for item in items)
            rain_total = round(sum(item["rain_3h_mm"] for item in items), 2)
            max_wind = max((item["wind_speed_mps"] or 0) for item in items)
            advisory = []
            if max_rain_probability >= 60 and rain_total >= 2:
                advisory.append({
                    "type": "irrigation",
                    "message": "Rain is likely with useful rainfall; check field moisture before irrigating.",
                })
            if max_rain_probability >= 60 and rain_total >= 1:
                advisory.append({
                    "type": "spraying",
                    "message": "Rain is likely; consider postponing spraying until after the rain and follow product-label guidance.",
                })
            if max_wind >= 5:
                advisory.append({
                    "type": "spraying",
                    "message": "Forecast wind may increase spray drift; avoid spraying during windy periods.",
                })
            daily.append({
                "date": forecast_date,
                # In OpenWeather's 5-day response temp_min/temp_max are not daily
                # extrema; calculate day extrema across the 3-hour point forecasts.
                "minimum_temperature_c": min(temperatures),
                "maximum_temperature_c": max(temperatures),
                "rain_total_mm": rain_total,
                "peak_precipitation_probability_percent": max_rain_probability,
                "maximum_wind_speed_mps": max_wind,
                "condition": descriptions.most_common(1)[0][0] if descriptions else "Unknown",
                "description": descriptions.most_common(1)[0][0] if descriptions else "",
                "advisories": advisory,
            })
        country = city.get("country", place.get("country", ""))
        return {"location": city.get("name") or place["name"],
                "state": place.get("state") or None,
                "country": country,
                "timezone": timezone_name,
                "latitude": (city.get("coord") or {}).get("lat", place["lat"]),
                "longitude": (city.get("coord") or {}).get("lon", place["lon"]),
                "forecast": forecast[:40], "daily": daily}

    async def current(self, location: str | None = None, lat: float | None = None,
                      lon: float | None = None, country: str | None = None,
                      state: str | None = None) -> dict[str, Any]:
        return await self._fetch("current", location, lat, lon, country, state)

    async def forecast(self, location: str | None = None, lat: float | None = None,
                       lon: float | None = None, country: str | None = None,
                       state: str | None = None) -> dict[str, Any]:
        return await self._fetch("forecast", location, lat, lon, country, state)


weather_api = WeatherApi()
