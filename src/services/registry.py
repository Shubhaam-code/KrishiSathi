"""Service dependency registry managing shared service instances."""

from __future__ import annotations

from functools import lru_cache

from src.core.config import Settings, get_settings
from src.services.cache import CacheService
from src.services.domain_services import (
    AdvisoryService,
    DiseaseService,
    FarmOrchestratorService,
    MarketService,
)


class ServiceRegistry:
    """Central dependency container wiring services, caching, and orchestrators."""

    def __init__(self, settings: Settings) -> None:
        self.cache = CacheService(
            redis_url=settings.redis_url,
            default_ttl_seconds=settings.cache_ttl_seconds,
        )
        self.disease = DiseaseService(cache=self.cache)
        self.advisory = AdvisoryService()
        self.market = MarketService(cache=self.cache)
        self.orchestrator = FarmOrchestratorService(
            advisory_service=self.advisory,
            market_service=self.market,
        )

    async def close(self) -> None:
        """Release held service resources cleanly."""
        await self.cache.close()


@lru_cache(maxsize=1)
def get_service_registry() -> ServiceRegistry:
    """Return a cached ServiceRegistry bound to application settings."""
    return ServiceRegistry(get_settings())
