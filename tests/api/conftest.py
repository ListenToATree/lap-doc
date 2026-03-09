"""Shared pytest fixtures for API regression tests."""

import os
from typing import Any

import pytest
import requests

BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:18000").rstrip("/")
FRONT_BASE_URL = os.getenv("FRONT_BASE_URL", "http://127.0.0.1:5173").rstrip("/")


def _backend_reachable() -> bool:
    """Check if the backend responds to HTTP within a short timeout."""
    try:
        resp = requests.get(BASE_URL + "/", timeout=5)
        return True
    except Exception:
        return False


_SKIP_MSG = f"Backend not reachable at {BASE_URL}"

# Evaluate once at import time so collection is fast
_BACKEND_UP = _backend_reachable()


@pytest.fixture(scope="session", autouse=True)
def require_backend():
    if not _BACKEND_UP:
        pytest.skip(_SKIP_MSG)


@pytest.fixture(scope="session")
def api_base_url() -> str:
    return BASE_URL


@pytest.fixture(scope="session")
def front_base_url() -> str:
    return FRONT_BASE_URL


@pytest.fixture(scope="session")
def session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"Accept": "application/json"})
    return s


@pytest.fixture(scope="session")
def test_user_payload() -> dict[str, Any]:
    return {
        "username": os.getenv("API_TEST_USERNAME", ""),
        "password": os.getenv("API_TEST_PASSWORD", ""),
    }


@pytest.fixture(scope="session")
def maybe_token(
    session: requests.Session,
    api_base_url: str,
    test_user_payload: dict[str, Any],
) -> str | None:
    """Login when credentials are provided; otherwise return None."""
    if not test_user_payload["username"] or not test_user_payload["password"]:
        return None
    resp = session.post(
        f"{api_base_url}/user/login", json=test_user_payload, timeout=20
    )
    if resp.status_code != 200:
        return None
    data = resp.json()
    token = (data.get("data") or {}).get("token")
    return token
