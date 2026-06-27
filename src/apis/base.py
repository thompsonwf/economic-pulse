"""Base API client for the Economic Pulse ETL pipeline."""

import logging
from typing import Optional

import requests
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class BaseAPI:
    """Base class for all API clients in the Economic Pulse pipeline.

    Manages a persistent HTTP session and provides standardized error
    handling for all downstream API implementations. Subclasses are
    responsible for authentication; this class is intentionally
    credential-agnostic.

    Args:
        base_url: The root URL for the API (e.g., 'https://api.example.com/v1').
    """

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()

    def _make_request(
        self, endpoint: str, params: Optional[dict] = None
    ) -> Optional[dict]:
        """Execute a GET request and return the parsed JSON response.

        Constructs the full URL from base_url and endpoint, enforces a
        10-second timeout, and handles all network and HTTP errors
        gracefully by logging the failure and returning None.

        Args:
            endpoint: The API endpoint path (e.g., '/series/observations').
            params: Optional dictionary of query parameters.

        Returns:
            Parsed JSON response as a dict, or None if the request fails.
        """
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            logger.error("Request timed out after 10 seconds: %s", url)
            return None
        except requests.exceptions.HTTPError as e:
            logger.error(
                "HTTP %s error for URL %s: %s",
                e.response.status_code,
                url,
                e,
            )
            return None
        except requests.exceptions.RequestException as e:
            logger.error("Network error for URL %s: %s", url, e)
            return None
