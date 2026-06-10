import logging
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logger = logging.getLogger(__name__)


class UniFiError(Exception):
    pass


class MockUniFiController:
    """Drop-in replacement that always succeeds — use when UNIFI_MOCK=true."""

    def authorize_guest(self, mac: str, minutes: int = 480, ap_mac: str | None = None):
        logger.info("MOCK: authorized %s for %d minutes", mac, minutes)
        return {"meta": {"rc": "ok"}, "data": []}


class UniFiController:
    """
    Thin client for the UniFi Controller REST API.
    Supports both classic (CloudKey / Network Controller) and UDM-based controllers.
    """

    def __init__(self, host, port, username, password, site="default",
                 controller_type="classic", verify_ssl=False):
        self.username = username
        self.password = password
        self.site = site
        self.controller_type = controller_type
        self.verify_ssl = verify_ssl
        self.session = requests.Session()
        self.session.verify = verify_ssl

        if controller_type == "udm":
            self.base_url = f"https://{host}"
            self._login_url = f"{self.base_url}/api/auth/login"
            self._stamgr_url = f"{self.base_url}/proxy/network/api/s/{site}/cmd/stamgr"
            self._logout_url = f"{self.base_url}/api/auth/logout"
        else:
            self.base_url = f"https://{host}:{port}"
            self._login_url = f"{self.base_url}/api/login"
            self._stamgr_url = f"{self.base_url}/api/s/{site}/cmd/stamgr"
            self._logout_url = f"{self.base_url}/api/logout"

    def _login(self):
        payload = {"username": self.username, "password": self.password}
        try:
            resp = self.session.post(self._login_url, json=payload, timeout=10)
            resp.raise_for_status()
            if self.controller_type == "udm":
                csrf = resp.headers.get("X-Csrf-Token") or resp.cookies.get("csrf_token")
                if csrf:
                    self.session.headers.update({"X-Csrf-Token": csrf})
        except requests.RequestException as exc:
            raise UniFiError(f"Login failed: {exc}") from exc

    def _logout(self):
        try:
            self.session.post(self._logout_url, timeout=5)
        except requests.RequestException:
            pass

    def authorize_guest(self, mac: str, minutes: int = 480, ap_mac: str | None = None):
        """
        Authorize a guest MAC address.  Logs in, authorizes, then logs out.
        Raises UniFiError on failure.
        """
        self._login()
        try:
            payload: dict = {"cmd": "authorize-guest", "mac": mac, "minutes": minutes}
            if ap_mac:
                payload["ap_mac"] = ap_mac
            resp = self.session.post(self._stamgr_url, json=payload, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            if data.get("meta", {}).get("rc") != "ok":
                raise UniFiError(f"Controller returned error: {data}")
            return data
        except requests.RequestException as exc:
            raise UniFiError(f"Authorization failed: {exc}") from exc
        finally:
            self._logout()
