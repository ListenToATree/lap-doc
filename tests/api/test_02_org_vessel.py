"""TC-OV: Organization & Vessel endpoint tests."""

import requests

from tests.api.helpers import assert_ok_response


class TestCompany:
    """TC-OV01"""

    def test_company_list(self, session: requests.Session, api_base_url: str):
        resp = session.get(f"{api_base_url}/company", timeout=10)
        body = assert_ok_response(resp)
        assert isinstance(body["data"], list)


class TestVessel:
    """TC-OV02"""

    def test_vessel_list(self, session: requests.Session, api_base_url: str):
        resp = session.get(f"{api_base_url}/vessel", timeout=10)
        body = assert_ok_response(resp)
        assert isinstance(body["data"], list)


class TestUser:
    """TC-OV03: user list is auth-aware."""

    def test_user_list(
        self,
        session: requests.Session,
        api_base_url: str,
        maybe_token: str | None,
    ):
        headers = {}
        if maybe_token:
            headers["Token"] = maybe_token
        resp = session.get(
            f"{api_base_url}/user", headers=headers, timeout=10
        )
        # Without token may return 200 (open) or 401 (protected)
        assert resp.status_code in (200, 401), f"Unexpected {resp.status_code}"
