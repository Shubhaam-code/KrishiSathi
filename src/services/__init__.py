"""Service layer integrating AI/ML, agronomy, market, caching, and background tasks."""

from src.services.cache import CacheService, build_cache_key
from src.services.domain_services import (
    AdvisoryService,
    DiseaseService,
    FarmOrchestratorService,
    MarketService,
)
from src.services.registry import ServiceRegistry, get_service_registry
from src.services.tasks import (
    celery_app,
    generate_farm_advisory_report_task,
    process_disease_scan_task,
    refresh_market_prices_task,
)

__all__ = [
    "AdvisoryService",
    "CacheService",
    "DiseaseService",
    "FarmOrchestratorService",
    "MarketService",
    "ServiceRegistry",
    "build_cache_key",
    "celery_app",
    "generate_farm_advisory_report_task",
    "get_service_registry",
    "process_disease_scan_task",
    "refresh_market_prices_task",
]
