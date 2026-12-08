"""Request context, timing, CORS, and structured access logging middleware."""
from __future__ import annotations
import logging, time, uuid
from fastapi import FastAPI, Request
from starlette.middleware.cors import CORSMiddleware
from src.core.config import Settings

logger = logging.getLogger("krishisathi.http")

def register_middleware(app: FastAPI, settings: Settings) -> None:
    @app.middleware("http")
    async def request_context(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.state.request_id = request_id
        started = time.perf_counter()
        status_code = 500
        try:
            response = await call_next(request)
            status_code = response.status_code
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time-Ms"] = f"{(time.perf_counter() - started) * 1000:.3f}"
            return response
        except Exception:
            logger.exception("Request failed", extra={"request_id": request_id, "method": request.method, "path": request.url.path})
            raise
        finally:
            logger.info("HTTP request", extra={"request_id": request_id, "method": request.method, "path": request.url.path, "status_code": status_code, "duration_ms": round((time.perf_counter() - started) * 1000, 3)})

    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
