"""Celery application configuration and asynchronous background tasks."""

from __future__ import annotations

from typing import Any, Dict

from celery import Celery

from src.core.config import get_settings


def create_celery_app() -> Celery:
    """Create and configure the KrishiSathi Celery worker instance."""
    settings = get_settings()
    celery = Celery(
        "krishisathi",
        broker=settings.celery_broker_url,
        backend=settings.celery_result_backend,
    )
    celery.conf.update(
        task_serializer="json",
        result_serializer="json",
        accept_content=["json"],
        timezone="Asia/Kolkata",
        enable_utc=True,
        task_track_started=True,
    )
    return celery


celery_app = create_celery_app()


@celery_app.task(name="krishisathi.tasks.process_disease_scan")
def process_disease_scan_task(scan_id: int, predicted_class: str, confidence: float) -> Dict[str, Any]:
    """Post-process a saved disease scan for notifications and analytics aggregation."""
    severity = "high" if confidence >= 0.80 else "moderate"
    return {
        "scan_id": scan_id,
        "predicted_class": predicted_class,
        "confidence": confidence,
        "severity": severity,
        "status": "processed",
    }


@celery_app.task(name="krishisathi.tasks.refresh_market_prices")
def refresh_market_prices_task(crop_name: str, state: str | None = None) -> Dict[str, Any]:
    """Scheduled background task to refresh mandi price caches."""
    return {
        "crop_name": crop_name,
        "state": state or "all",
        "status": "refresh_scheduled",
    }


@celery_app.task(name="krishisathi.tasks.generate_farm_advisory_report")
def generate_farm_advisory_report_task(
    farm_id: int, crop_name: str, language: str = "en"
) -> Dict[str, Any]:
    """Assemble an asynchronous multi-module advisory summary payload for a farm."""
    return {
        "farm_id": farm_id,
        "crop_name": crop_name,
        "language": language,
        "sections": ["yield", "fertilizer", "irrigation", "market"],
        "status": "generated",
    }
