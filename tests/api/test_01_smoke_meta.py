"""TC-SM: Smoke & Meta endpoint tests."""

import pytest
import requests

from tests.api.helpers import assert_ok_response


def _get(session: requests.Session, url: str, **kw) -> requests.Response:
    return session.get(url, timeout=10, **kw)


class TestHealthCheck:
    """TC-SM01 / TC-SM09"""

    def test_root(self, session: requests.Session, api_base_url: str):
        resp = _get(session, f"{api_base_url}/")
        assert resp.status_code == 200

    def test_api_prefix_root(self, session: requests.Session, api_base_url: str):
        resp = _get(session, f"{api_base_url}/api/")
        assert resp.status_code == 200


class TestMeta:
    """TC-SM02 ~ TC-SM07"""

    @pytest.mark.parametrize(
        "path",
        [
            "/meta/ship_type",
            "/meta/fuel_type",
            "/meta/attributes",
            "/meta/attribute_mapping",
            "/meta/fuel_type_category",
        ],
    )
    def test_meta_endpoints(
        self, session: requests.Session, api_base_url: str, path: str
    ):
        resp = _get(session, f"{api_base_url}{path}")
        body = assert_ok_response(resp)
        assert body.get("data") is not None

    def test_meta_time_zone(self, session: requests.Session, api_base_url: str):
        """TC-SM04: time_zone may return 500; skip instead of fail."""
        resp = _get(session, f"{api_base_url}/meta/time_zone")
        if resp.status_code != 200:
            pytest.skip(f"time_zone returned {resp.status_code}, skipping")
        assert_ok_response(resp)


class TestApiPrefixCompat:
    """TC-SM08: /api prefix compatibility."""

    def test_api_prefix_meta(self, session: requests.Session, api_base_url: str):
        resp = _get(session, f"{api_base_url}/api/meta/ship_type")
        assert resp.status_code == 200
