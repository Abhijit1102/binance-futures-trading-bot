"""
Binance Futures Testnet REST API client.

Handles authentication (HMAC-SHA256), request signing, HTTP communication,
and normalised error responses.
"""

import hashlib
import hmac
import time
import urllib.parse
from typing import Any, Dict, Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from bot.logging_config import get_logger

logger = get_logger(__name__)

TESTNET_BASE_URL = "https://testnet.binancefuture.com"
DEFAULT_TIMEOUT = 10  # seconds
MAX_RETRIES = 3
BACKOFF_FACTOR = 0.5


class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error payload."""

    def __init__(self, code: int, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(f"Binance API error {code}: {message}")


class BinanceNetworkError(Exception):
    """Raised on network-level failures (timeout, connection error, etc.)."""


class BinanceClient:
    """
    Thin wrapper around the Binance Futures Testnet REST API.

    Responsibilities:
    - Build and sign requests (HMAC-SHA256).
    - Send HTTP requests with retry logic.
    - Parse and surface API-level errors as typed exceptions.

    Args:
        api_key:    Binance API key.
        api_secret: Binance API secret.
        base_url:   Base URL (defaults to Testnet).
        timeout:    Per-request timeout in seconds.
    """

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = TESTNET_BASE_URL,
        timeout: int = DEFAULT_TIMEOUT,
    ) -> None:
        if not api_key or not api_secret:
            raise ValueError("api_key and api_secret must be non-empty strings.")

        self._api_key = api_key
        self._api_secret = api_secret
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._session = self._build_session()
        logger.info("BinanceClient initialised (base_url=%s)", self._base_url)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _build_session(self) -> requests.Session:
        """Create a requests Session with retry logic and default headers."""
        session = requests.Session()
        retry = Retry(
            total=MAX_RETRIES,
            backoff_factor=BACKOFF_FACTOR,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST", "DELETE"],
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        session.headers.update({"X-MBX-APIKEY": self._api_key})
        return session

    def _sign(self, params: Dict[str, Any]) -> str:
        """
        Generate HMAC-SHA256 signature for the given query-string parameters.

        Args:
            params: Request parameters (must include timestamp).

        Returns:
            Hex-encoded signature string.
        """
        query_string = urllib.parse.urlencode(params)

        signature = hmac.new(
            self._api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

        return signature

    @staticmethod
    def _timestamp() -> int:
        """Return current UTC time in milliseconds."""
        return int(time.time() * 1000)

    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """
        Parse the HTTP response and raise on errors.

        Args:
            response: Raw requests.Response object.

        Returns:
            Parsed JSON payload as a dict.

        Raises:
            BinanceAPIError: If the API returns an error code.
        """
        logger.debug(
            "HTTP %s %s → status=%s body=%s",
            response.request.method,
            response.url,
            response.status_code,
            response.text[:500],
        )

        try:
            data = response.json()
        except ValueError:
            raise BinanceAPIError(
                -1,
                f"Non-JSON response (HTTP {response.status_code}): {response.text[:200]}",
            )

        # Binance surfaces errors as {"code": <negative int>, "msg": "..."}
        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            raise BinanceAPIError(code=data["code"], message=data.get("msg", "Unknown error"))

        if not response.ok:
            raise BinanceAPIError(
                response.status_code,
                f"HTTP {response.status_code}: {response.text[:200]}",
            )

        return data

    # ------------------------------------------------------------------
    # Public API methods
    # ------------------------------------------------------------------

    def post_signed(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:

        params = params or {}

        params["timestamp"] = self._timestamp()
        params["recvWindow"] = 5000

        signature = self._sign(params)
        params["signature"] = signature

        url = f"{self._base_url}{endpoint}"

        logger.info(
            "POST %s | params=%s",
            endpoint,
            {k: v for k, v in params.items() if k != "signature"},
        )

        try:
            response = self._session.post(
                url,
                data=params,
                timeout=self._timeout,
            )

        except requests.exceptions.Timeout as exc:
            raise BinanceNetworkError(
                f"Request timed out after {self._timeout}s."
            ) from exc

        except requests.exceptions.ConnectionError as exc:
            raise BinanceNetworkError(f"Connection error: {exc}") from exc

        except requests.exceptions.RequestException as exc:
            raise BinanceNetworkError(f"Unexpected network error: {exc}") from exc

        return self._handle_response(response)
