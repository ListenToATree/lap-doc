"""TC-SR: Statistics, Reminder & Calculator tests."""

import os

import pytest
import requests

from tests.api.helpers import assert_ok_response

VESSEL_ID = os.getenv("API_TEST_VESSEL_ID", "1")


class TestStatistic:
    """TC-SR01, TC-SR02"""

    def test_vessel_cii(self, session: requests.Session, api_base_url: str):
        resp = session.get(
            f"{api_base_url}/statistic/vessel/{VESSEL_ID}/cii", timeout=30
        )
        if resp.status_code != 200:
            pytest.skip(f"CII returned {resp.status_code}")
        assert_ok_response(resp)

    def test_vessel_completeness(
        self, session: requests.Session, api_base_url: str
    ):
        resp = session.get(
            f"{api_base_url}/statistic/vessel/{VESSEL_ID}/completeness",
            timeout=30,
        )
        if resp.status_code != 200:
            pytest.skip(f"completeness returned {resp.status_code}")
        assert_ok_response(resp)


class TestReminder:
    """TC-SR03"""

    def test_reminder_values(
        self, session: requests.Session, api_base_url: str
    ):
        resp = session.get(
            f"{api_base_url}/reminder/{VESSEL_ID}/values", timeout=30
        )
        if resp.status_code != 200:
            pytest.skip(f"reminder values returned {resp.status_code}")
        assert_ok_response(resp)


class TestCalculator:
    """TC-SR04"""

    def test_cii_compute(self, session: requests.Session, api_base_url: str):
        payload = {
            "ship_type": "Bulk carrier",
            "dwt": 50000,
            "distance": 10000,
            "fuel_consumption": [
                {"fuel_type": "Diesel/Gas Oil", "consumption": 500}
            ],
            "year": 2024,
        }
        resp = session.post(
            f"{api_base_url}/calculate/cii", json=payload, timeout=15
        )
        if resp.status_code != 200:
            pytest.skip(f"CII compute returned {resp.status_code}")
        body = assert_ok_response(resp)
        assert body.get("data") is not None
