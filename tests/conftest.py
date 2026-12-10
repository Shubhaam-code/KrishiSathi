"""Shared test fixtures.

Every feature router is mounted behind ``require_authenticated_user`` (see
``src/api/routes/__init__.py``). Most tests exercise feature behaviour rather than
authentication, so by default the router-level gate is satisfied with a test user.

* Per-route checks that call ``get_current_user`` directly (``/auth/me``, buyers,
  groups, value addition) are NOT overridden and still need a real token.
* Tests marked ``@pytest.mark.real_auth`` keep the gate fully enforced; see
  ``tests/test_auth_gate.py``.
"""

from __future__ import annotations

import pytest
from starlette.testclient import TestClient

from src.auth.dependencies import require_authenticated_user
from src.auth.schemas import UserResponse, UserRole

TEST_USER = UserResponse(id="test-user", username="test_farmer", email="test@krishisathi.in", role=UserRole.FARMER)


def _test_user() -> UserResponse:
    return TEST_USER


@pytest.fixture(autouse=True)
def _bypass_feature_auth_gate(request, monkeypatch):
    if request.node.get_closest_marker("real_auth"):
        yield
        return

    original_init = TestClient.__init__

    def init_with_gate_override(self, app, *args, **kwargs):
        overrides = getattr(app, "dependency_overrides", None)
        if overrides is not None:
            overrides.setdefault(require_authenticated_user, _test_user)
        original_init(self, app, *args, **kwargs)

    monkeypatch.setattr(TestClient, "__init__", init_with_gate_override)
    yield
