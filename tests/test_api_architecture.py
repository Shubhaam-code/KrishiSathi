"""Tests for the KrishiSathi FastAPI backend architecture (Issue #23)."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.testclient import TestClient

from src.api.main import app, create_app
from src.core.exceptions import BadRequestError, NotFoundError


def test_root_and_openapi_docs() -> None:
    """Root metadata and Swagger/ReDoc endpoints are available."""
    client = TestClient(app)

    root_resp = client.get("/")
    assert root_resp.status_code == 200
    body = root_resp.json()
    assert body["api_v1"] == "/api/v1"
    assert body["docs"] == "/docs"
    assert body["redoc"] == "/redoc"

    assert client.get("/docs").status_code == 200
    assert client.get("/redoc").status_code == 200

    openapi_resp = client.get("/openapi.json")
    assert openapi_resp.status_code == 200
    assert openapi_resp.json()["info"]["title"] == "KrishiSathi Backend API"


def test_health_and_readiness_endpoints() -> None:
    """Health and readiness endpoints return standardized APIResponse envelopes."""
    client = TestClient(app)

    health_resp = client.get("/api/v1/health")
    assert health_resp.status_code == 200
    health_data = health_resp.json()
    assert health_data["success"] is True
    assert health_data["data"]["status"] == "ok"
    assert health_data["data"]["service"] == "KrishiSathi Backend API"

    ready_resp = client.get("/api/v1/health/ready")
    assert ready_resp.status_code == 200
    ready_data = ready_resp.json()
    assert ready_data["success"] is True
    assert ready_data["data"]["status"] == "ready"
    assert ready_data["data"]["checks"]["api_router"] == "ready"


def test_api_v1_discovery_endpoint() -> None:
    """API v1 index reports prefix, version, and registered v1 routes."""
    client = TestClient(app)

    resp = client.get("/api/v1/")
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["success"] is True
    assert payload["data"]["api_version"] == "v1"
    assert "/api/v1/health" in payload["data"]["available_routes"]
    assert "/api/v1/health/ready" in payload["data"]["available_routes"]


def test_request_context_headers() -> None:
    """Middleware attaches X-Request-ID and X-Process-Time-Ms headers."""
    client = TestClient(app)

    generated = client.get("/api/v1/health")
    assert "X-Request-ID" in generated.headers
    assert "X-Process-Time-Ms" in generated.headers
    assert float(generated.headers["X-Process-Time-Ms"]) >= 0.0

    propagated = client.get("/api/v1/health", headers={"X-Request-ID": "req-123"})
    assert propagated.headers["X-Request-ID"] == "req-123"


def test_standardized_error_responses() -> None:
    """Custom AppExceptions, 404s, validation errors, and 500s use ErrorResponse."""
    test_app = create_app()
    test_router = APIRouter()

    @test_router.get("/bad/{item_id}")
    async def bad_route(item_id: int) -> dict[str, int]:
        if item_id == 0:
            raise BadRequestError("item_id must be positive.")
        if item_id == 999:
            raise NotFoundError("Item not found.", details={"item_id": item_id})
        if item_id == 500:
            raise RuntimeError("boom")
        return {"item_id": item_id}

    test_app.include_router(test_router, prefix="/api/v1/test")
    client = TestClient(test_app, raise_server_exceptions=False)

    not_found_route = client.get("/api/v1/does-not-exist", headers={"X-Request-ID": "err-404"})
    assert not_found_route.status_code == 404
    assert not_found_route.json() == {
        "success": False,
        "error": {
            "code": "HTTP_404",
            "message": "Not Found",
            "request_id": "err-404",
        },
    }

    bad_req = client.get("/api/v1/test/bad/0", headers={"X-Request-ID": "err-400"})
    assert bad_req.status_code == 400
    assert bad_req.json()["error"]["code"] == "BAD_REQUEST"
    assert bad_req.json()["error"]["request_id"] == "err-400"

    custom_404 = client.get("/api/v1/test/bad/999")
    assert custom_404.status_code == 404
    assert custom_404.json()["error"]["code"] == "NOT_FOUND"
    assert custom_404.json()["error"]["details"] == {"item_id": 999}

    validation_err = client.get("/api/v1/test/bad/not-an-int")
    assert validation_err.status_code == 422
    assert validation_err.json()["error"]["code"] == "VALIDATION_ERROR"
    assert isinstance(validation_err.json()["error"]["details"], list)

    unhandled_err = client.get("/api/v1/test/bad/500")
    assert unhandled_err.status_code == 500
    assert unhandled_err.json()["error"]["code"] == "INTERNAL_SERVER_ERROR"
