"""
API client for the Saviynt EIC REST API.

Handles OAuth token authentication and provides HTTP methods
for the /ECM/api/v5/ endpoints.
"""

import logging
import time
from typing import Any, Dict, Optional

import requests

from saviynt_mcp.utils.config import ServerConfig

logger = logging.getLogger(__name__)


class SaviyntAPIClient:
    """HTTP client for Saviynt EIC REST API with automatic token management."""

    def __init__(self, config: ServerConfig):
        self.config = config
        self.base_url = config.url.rstrip("/")
        self.api_path = f"{self.base_url}/ECM/api/v5"
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "Content-Type": "application/json",
        })
        self._access_token: Optional[str] = None
        self._token_expiry: float = 0

    def _ensure_token(self):
        """Obtain or refresh the OAuth access token."""
        if self._access_token and time.time() < self._token_expiry:
            return

        login_url = f"{self.base_url}/ECM/api/login"
        payload = {
            "username": self.config.username,
            "password": self.config.password,
        }
        logger.debug(f"Authenticating to {login_url}")
        resp = requests.post(login_url, json=payload, timeout=self.config.timeout)
        resp.raise_for_status()
        data = resp.json()

        self._access_token = data.get("access_token") or data.get("token")
        if not self._access_token:
            raise ValueError(f"No access_token in login response: {data}")

        # Default token lifetime: 25 minutes (Saviynt default is ~30 min)
        expires_in = data.get("expires_in", 1500)
        self._token_expiry = time.time() + expires_in - 60  # refresh 1 min early

        self.session.headers["Authorization"] = f"Bearer {self._access_token}"
        logger.info("Saviynt authentication successful")

    def post(self, endpoint: str, json: Optional[Dict[str, Any]] = None) -> requests.Response:
        """
        Send a POST request to a Saviynt API endpoint.

        Most Saviynt v5 APIs use POST for both reads and writes.
        """
        self._ensure_token()
        url = f"{self.api_path}/{endpoint.lstrip('/')}"
        logger.debug(f"POST {url}")
        resp = self.session.post(url, json=json or {}, timeout=self.config.timeout)
        resp.raise_for_status()
        return resp

    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> requests.Response:
        """Send a GET request to a Saviynt API endpoint."""
        self._ensure_token()
        url = f"{self.api_path}/{endpoint.lstrip('/')}"
        logger.debug(f"GET {url}")
        resp = self.session.get(url, params=params, timeout=self.config.timeout)
        resp.raise_for_status()
        return resp
