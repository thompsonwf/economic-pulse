"""FRED API client for the Economic Pulse ETL pipeline."""

import logging
import os
from typing import Optional

from .base import BaseAPI

logger = logging.getLogger(__name__)

FRED_BASE_URL = "https://api.stlouisfed.org/fred"


class FredClient(BaseAPI):
    """API client for the Federal Reserve Economic Data (FRED) API.

    Inherits session management, timeouts, and structured error handling
    from BaseAPI. Targets the /series/observations endpoint to retrieve
    economic time-series data points.

    Raises:
        ValueError: If FRED_API_KEY is not present in the environment.
    """

    def __init__(self) -> None:
        api_key = os.getenv("FRED_API_KEY")
        if not api_key:
            raise ValueError(
                "FRED_API_KEY is not set. Add it to your .env file."
            )
        self._api_key = api_key
        super().__init__(FRED_BASE_URL)

    def get_series_data(self, series_id: str, **kwargs) -> Optional[dict]:
        """Fetch time-series observation data for a given FRED series.

        Automatically appends api_key and file_type=json to every request.
        Any additional keyword arguments are forwarded as FRED query
        parameters (e.g., observation_start, observation_end, frequency).

        Args:
            series_id: The FRED series identifier (e.g., 'GDP', 'UNRATE').
            **kwargs: Optional FRED query modifiers forwarded as-is.

        Returns:
            Parsed JSON response dict containing observation data,
            or None if the request fails.
        """
        params = {
            "series_id": series_id,
            "api_key": self._api_key,
            "file_type": "json",
            **kwargs,
        }
        return self._make_request("series/observations", params=params)
