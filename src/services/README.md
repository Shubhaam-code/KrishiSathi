# KrishiSathi Module Integration Layer (`src/services/`)

Service layer coordinating data flow across ML inference, agronomy, market intelligence, Redis caching, and Celery background tasks (Issue #27).

## Components

- **`cache.py` (`CacheService`):** Async JSON caching using Redis (`REDIS_URL`) with automatic in-memory TTL fallback when Redis is unavailable in local development or tests.
- **`domain_services.py`:**
  - `DiseaseService`: Caches leaf disease inference results by image SHA-256 digest.
  - `AdvisoryService`: Coordinates yield prediction, fertilizer planning, and profit calculations.
  - `MarketService`: Queries `MarketPrice` records with cache-aside lookup.
  - `FarmOrchestratorService`: Chains `yield_forecast -> market_summary -> profit_estimate -> fertilizer_plan` into a single `evaluate_farm_outlook()` pipeline.
- **`registry.py` (`ServiceRegistry`):** Centralized dependency container (`get_service_registry()`) managing service lifetimes.
- **`tasks.py` (`celery_app`):** Celery task definitions (`process_disease_scan`, `refresh_market_prices`, `generate_farm_advisory_report`) backed by Redis broker/result backend.
