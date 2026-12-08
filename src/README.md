# KrishiSathi Backend API Architecture

Modular FastAPI backend architecture for the **KrishiSathi AI** platform (Issue #23).

## Directory Structure

```text
src/
├── api/
│   ├── main.py             # FastAPI app factory, OpenAPI config, lifespan
│   ├── dependencies.py     # Reusable FastAPI dependencies
│   ├── schemas.py          # Standard response & error envelope schemas
│   └── routes/
│       ├── __init__.py     # Versioned router aggregation (/api/v1)
│       ├── health.py       # /api/v1/health and /api/v1/health/ready
│       ├── system.py       # /api/v1 metadata & route discovery
│       ├── disease.py      # POST /api/v1/disease/detect
│       ├── yield_pred.py   # POST /api/v1/yield/predict
│       ├── fertilizer.py   # POST /api/v1/fertilizer/recommend
│       ├── irrigation.py   # GET  /api/v1/irrigation/status
│       ├── market.py       # GET  /api/v1/market/summary
│       └── profit.py       # POST /api/v1/profit/estimate
├── core/
│   ├── config.py           # Environment-backed Settings (pydantic-settings)
│   ├── exceptions.py       # AppException hierarchy & global handlers
│   └── middleware.py       # CORS, X-Request-ID correlation, latency timing
├── models/                 # SQLAlchemy ORM models & schemas (Issue #24)
├── database/               # PostgreSQL pooling & Alembic migrations (Issue #26)
├── services/               # AI/ML module integration services (Issue #27)
├── auth/                   # JWT authentication & authorization (Issue #18)
├── validators/             # Data validation pipelines (Issue #13)
└── modules/                # Feature modules (market, profit, buyers, groups)
```

## Architecture Highlights

- **API Versioning (`/api/v1`):** All domain routers are aggregated under `api_v1_router` in `src/api/routes/__init__.py` and mounted at `Settings.api_v1_prefix` (`/api/v1`).
- **Standardized Error Handling:** `src/core/exceptions.py` defines `AppException` subclasses (`BadRequestError`, `UnauthorizedError`, `ForbiddenError`, `NotFoundError`, `ConflictError`, `ServiceUnavailableError`) and registers global handlers returning:
  ```json
  {
    "success": false,
    "error": {
      "code": "NOT_FOUND",
      "message": "Resource not found.",
      "request_id": "..."
    }
  }
  ```
- **Middleware:** Every request receives an `X-Request-ID` header (preserved if sent by the caller, otherwise generated) and an `X-Process-Time-Ms` timing header, alongside configurable CORS origins.
- **Interactive API Docs:** Swagger UI is served at `/docs`, ReDoc at `/redoc`, and the OpenAPI schema at `/openapi.json`.

## Quick Start

1. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure environment variables (optional):**
   ```bash
   cp .env.example .env
   ```

3. **Run the FastAPI server:**
   ```bash
   uvicorn src.api.main:app --reload
   ```
   - Root info: http://127.0.0.1:8000/
   - Swagger UI: http://127.0.0.1:8000/docs
   - ReDoc: http://127.0.0.1:8000/redoc
   - Health check: http://127.0.0.1:8000/api/v1/health

4. **Run backend tests:**
   ```bash
   pytest tests -v
   ```
