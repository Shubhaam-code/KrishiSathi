"""Tests for the service integration layer, caching, Celery tasks, and orchestrator."""

from __future__ import annotations

import asyncio
from pathlib import Path

from src.core.config import Settings
from src.database import DatabaseManager
from src.database.seed import run_seed
from src.services import (
    CacheService,
    DiseaseService,
    ServiceRegistry,
    build_cache_key,
    celery_app,
    generate_farm_advisory_report_task,
    process_disease_scan_task,
)


def test_cache_service_memory_fallback_and_key_determinism() -> None:
    """CacheService falls back cleanly to in-memory TTL store when Redis is unreachable."""
    key_a = build_cache_key("market", {"crop": "Wheat", "state": "MP"})
    key_b = build_cache_key("market", {"state": "MP", "crop": "Wheat"})
    assert key_a == key_b

    cache = CacheService(redis_url="redis://127.0.0.1:6399/0", default_ttl_seconds=60)
    cache._redis_unavailable = True

    async def _exercise() -> None:
        assert await cache.ping() == "memory_fallback"
        assert await cache.get_json(key_a) is None

        await cache.set_json(key_a, {"price": 2410})
        assert await cache.get_json(key_a) == {"price": 2410}

        await cache.delete(key_a)
        assert await cache.get_json(key_a) is None
        await cache.close()

    asyncio.run(_exercise())


def test_disease_service_caches_inference_by_image_hash() -> None:
    """DiseaseService invokes the detector once for identical image bytes."""
    calls = 0

    def _fake_detector(
        _raw: bytes, top_k: int, _gradcam: bool, language: str
    ) -> dict:
        nonlocal calls
        calls += 1
        return {
            "predicted_class": "Potato___Early_blight",
            "confidence": 0.93,
            "is_uncertain": False,
            "top_k": [{"class": "Potato___Early_blight", "confidence": 0.93}][:top_k],
            "advisory": {"language": language},
            "gradcam_base64": None,
        }

    cache = CacheService(redis_url="redis://127.0.0.1:6399/0")
    cache._redis_unavailable = True
    service = DiseaseService(cache=cache, detector=_fake_detector)

    async def _exercise() -> None:
        sample = b"\x89PNG\r\n\x1a\nleaf-bytes"
        first = await service.detect(sample, top_k=1, language="en")
        second = await service.detect(sample, top_k=1, language="en")
        assert first == second
        assert calls == 1
        await cache.close()

    asyncio.run(_exercise())


def test_farm_orchestrator_end_to_end_pipeline(tmp_path: Path) -> None:
    """FarmOrchestratorService chains yield, market prices, profit, and fertilizer plans."""
    db_url = f"sqlite+aiosqlite:///{tmp_path / 'orchestrator_test.db'}"
    asyncio.run(run_seed(db_url))

    settings = Settings(database_url=db_url, redis_url="redis://127.0.0.1:6399/0")
    registry = ServiceRegistry(settings)
    registry.cache._redis_unavailable = True
    manager = DatabaseManager(database_url=db_url)

    async def _exercise() -> None:
        try:
            async with manager.session_factory() as session:
                outlook = await registry.orchestrator.evaluate_farm_outlook(
                    session=session,
                    crop_name="Wheat",
                    area_acres=4.0,
                    state="Madhya Pradesh",
                    total_input_cost_inr=20000.0,
                    language="en",
                )
            assert outlook["effective_market_price_per_quintal"] == 2410.0
            assert outlook["yield_forecast"]["total_predicted_quintals"] > 0
            assert outlook["profit_estimate"]["gross_revenue_inr"] > 0
            assert len(outlook["fertilizer_plan"]["dosages"]) == 3
        finally:
            await registry.close()
            await manager.dispose()

    asyncio.run(_exercise())


def test_celery_tasks_registered_and_executable_eagerly() -> None:
    """Celery background tasks register cleanly and execute synchronously in eager mode."""
    assert "krishisathi.tasks.process_disease_scan" in celery_app.tasks
    assert "krishisathi.tasks.refresh_market_prices" in celery_app.tasks
    assert "krishisathi.tasks.generate_farm_advisory_report" in celery_app.tasks

    scan_res = process_disease_scan_task.apply(args=[101, "Tomato___Healthy", 0.95]).get()
    assert scan_res["status"] == "processed"
    assert scan_res["severity"] == "high"

    report_res = generate_farm_advisory_report_task.apply(args=[1, "Wheat", "hi"]).get()
    assert report_res["status"] == "generated"
    assert report_res["language"] == "hi"
