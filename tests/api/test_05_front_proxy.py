"""TC-FP: Frontend Vite proxy connectivity tests.

Gated behind RUN_FRONT_PROXY_TESTS=1 environment variable.
"""

import os

import pytest
import requests

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_FRONT_PROXY_TESTS", "") != "1",
    reason="Set RUN_FRONT_PROXY_TESTS=1 to enable front proxy tests",
)


class TestFrontProxy:
    """TC-FP01, TC-FP02"""

    def test_proxy_root(self, session: requests.Session, front_base_url: str):
        resp = session.get(f"{front_base_url}/api/", timeout=10)
        assert resp.status_code == 200

    def test_proxy_meta(self, session: requests.Session, front_base_url: str):
        resp = session.get(
            f"{front_base_url}/api/meta/ship_type", timeout=10
        )
        assert resp.status_code == 200
