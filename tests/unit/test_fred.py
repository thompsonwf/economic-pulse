"""Unit tests for FredClient."""

import pytest
import requests
from unittest.mock import Mock, patch

from src.apis.fred import FredClient


FAKE_API_KEY = "fake-test-key-abc123"

FAKE_OBSERVATIONS_RESPONSE = {
    "realtime_start": "2024-01-01",
    "realtime_end": "2024-01-01",
    "observation_start": "1947-01-01",
    "observation_end": "9999-12-31",
    "units": "lin",
    "output_type": 1,
    "file_type": "json",
    "order_by": "observation_date",
    "sort_order": "asc",
    "count": 2,
    "offset": 0,
    "limit": 100000,
    "observations": [
        {"realtime_start": "2024-01-01", "realtime_end": "2024-01-01", "date": "1947-01-01", "value": "243.164"},
        {"realtime_start": "2024-01-01", "realtime_end": "2024-01-01", "date": "1947-04-01", "value": "245.968"},
    ],
}


class TestFredClientInit:
    def test_raises_if_api_key_missing(self):
        """FredClient must fail fast when FRED_API_KEY is absent."""
        with patch.dict("os.environ", {}, clear=True):
            with pytest.raises(ValueError, match="FRED_API_KEY"):
                FredClient()

    @patch.dict("os.environ", {"FRED_API_KEY": FAKE_API_KEY})
    def test_initializes_successfully_with_key(self):
        """FredClient instantiates without error when the key is present."""
        client = FredClient()
        assert client._api_key == FAKE_API_KEY
        assert client.base_url == "https://api.stlouisfed.org/fred"


class TestGetSeriesData:
    @patch("requests.Session.get")
    @patch.dict("os.environ", {"FRED_API_KEY": FAKE_API_KEY})
    def test_happy_path_returns_observations(self, mock_get):
        """A successful request returns the parsed JSON observation dict."""
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = FAKE_OBSERVATIONS_RESPONSE
        mock_get.return_value = mock_response

        client = FredClient()
        result = client.get_series_data("GDP")

        assert result == FAKE_OBSERVATIONS_RESPONSE
        assert result["count"] == 2
        assert len(result["observations"]) == 2

    @patch("requests.Session.get")
    @patch.dict("os.environ", {"FRED_API_KEY": FAKE_API_KEY})
    def test_correct_params_are_sent(self, mock_get):
        """Required params (api_key, file_type, series_id) are always included."""
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = FAKE_OBSERVATIONS_RESPONSE
        mock_get.return_value = mock_response

        client = FredClient()
        client.get_series_data("UNRATE", observation_start="2020-01-01", frequency="m")

        _, call_kwargs = mock_get.call_args
        sent_params = call_kwargs["params"]

        assert sent_params["series_id"] == "UNRATE"
        assert sent_params["api_key"] == FAKE_API_KEY
        assert sent_params["file_type"] == "json"
        assert sent_params["observation_start"] == "2020-01-01"
        assert sent_params["frequency"] == "m"

    @patch("requests.Session.get")
    @patch.dict("os.environ", {"FRED_API_KEY": FAKE_API_KEY})
    def test_404_unknown_series_returns_none(self, mock_get):
        """A 404 HTTP error (unknown series) is handled gracefully; returns None."""
        mock_response = Mock()
        mock_response.status_code = 404
        http_error = requests.exceptions.HTTPError(response=mock_response)
        mock_response.raise_for_status.side_effect = http_error
        mock_get.return_value = mock_response

        client = FredClient()
        result = client.get_series_data("INVALID_SERIES_XYZ")

        assert result is None

    @patch("requests.Session.get")
    @patch.dict("os.environ", {"FRED_API_KEY": FAKE_API_KEY})
    def test_network_timeout_returns_none(self, mock_get):
        """A network timeout is handled gracefully; returns None."""
        mock_get.side_effect = requests.exceptions.Timeout

        client = FredClient()
        result = client.get_series_data("GDP")

        assert result is None
