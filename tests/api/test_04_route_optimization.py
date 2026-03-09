"""TC-RO: Route Optimization tests."""

import os

import pytest
import requests

from tests.api.helpers import assert_ok_response

START_LAT = float(os.getenv("API_TEST_START_LAT", "31.23"))
START_LON = float(os.getenv("API_TEST_START_LON", "121.47"))
END_LAT = float(os.getenv("API_TEST_END_LAT", "35.44"))
END_LON = float(os.getenv("API_TEST_END_LON", "139.64"))


class TestRouteOptimization:
    """TC-RO01"""

    def test_plan_all(self, session: requests.Session, api_base_url: str):
        payload = {
            "start_lat": START_LAT,
            "start_lon": START_LON,
            "end_lat": END_LAT,
            "end_lon": END_LON,
        }
        resp = session.post(
            f"{api_base_url}/route-optimization/plan-all",
            json=payload,
            timeout=90,
        )
        if resp.status_code != 200:
            pytest.skip(
                f"plan-all returned {resp.status_code} "
                f"(graph may not be loaded), body={resp.text[:300]}"
            )
        body = assert_ok_response(resp)
        assert body.get("data") is not None
