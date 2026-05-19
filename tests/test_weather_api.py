"""Tests for weather-service med mock af HTTP-kald."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from backend.services.weather import fetch_forecast, fetch_historical


MOCK_WEATHER_RESPONSE = {
    "daily": {
        "time": ["2024-06-01", "2024-06-02", "2024-06-03"],
        "temperature_2m_max": [20.0, 22.0, 18.0],
        "temperature_2m_min": [12.0, 14.0, 10.0],
        "temperature_2m_mean": [16.0, 18.0, 14.0],
        "precipitation_sum": [0.0, 3.0, 1.0],
        "windspeed_10m_max": [12.0, 8.0, 15.0],
    }
}


class TestFetchHistorical:
    @pytest.mark.asyncio
    async def test_returns_dict_with_daily_key(self) -> None:
        mock_response = MagicMock()
        mock_response.json.return_value = MOCK_WEATHER_RESPONSE
        mock_response.raise_for_status = MagicMock()

        with patch("backend.services.weather.httpx.AsyncClient") as mock_cls:
            mock_client = AsyncMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.get = AsyncMock(return_value=mock_response)
            mock_cls.return_value = mock_client

            result = await fetch_historical(55.67, 12.57, "2024-06-01", "2024-06-03")

        assert "daily" in result
        assert "time" in result["daily"]

    @pytest.mark.asyncio
    async def test_returns_correct_number_of_days(self) -> None:
        mock_response = MagicMock()
        mock_response.json.return_value = MOCK_WEATHER_RESPONSE
        mock_response.raise_for_status = MagicMock()

        with patch("backend.services.weather.httpx.AsyncClient") as mock_cls:
            mock_client = AsyncMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.get = AsyncMock(return_value=mock_response)
            mock_cls.return_value = mock_client

            result = await fetch_historical(55.67, 12.57, "2024-06-01", "2024-06-03")

        assert len(result["daily"]["time"]) == 3

    @pytest.mark.asyncio
    async def test_raises_on_http_error(self) -> None:
        import httpx as _httpx

        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = _httpx.HTTPStatusError(
            "Server error", request=MagicMock(), response=MagicMock()
        )

        with patch("backend.services.weather.httpx.AsyncClient") as mock_cls:
            mock_client = AsyncMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.get = AsyncMock(return_value=mock_response)
            mock_cls.return_value = mock_client

            with pytest.raises(_httpx.HTTPStatusError):
                await fetch_historical(55.67, 12.57, "2024-06-01", "2024-06-03")


class TestFetchForecast:
    @pytest.mark.asyncio
    async def test_returns_dict_with_daily_key(self) -> None:
        mock_response = MagicMock()
        mock_response.json.return_value = MOCK_WEATHER_RESPONSE
        mock_response.raise_for_status = MagicMock()

        with patch("backend.services.weather.httpx.AsyncClient") as mock_cls:
            mock_client = AsyncMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.get = AsyncMock(return_value=mock_response)
            mock_cls.return_value = mock_client

            result = await fetch_forecast(55.67, 12.57)

        assert "daily" in result

    @pytest.mark.asyncio
    async def test_raises_on_http_error(self) -> None:
        import httpx as _httpx

        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = _httpx.HTTPStatusError(
            "Server error", request=MagicMock(), response=MagicMock()
        )

        with patch("backend.services.weather.httpx.AsyncClient") as mock_cls:
            mock_client = AsyncMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.get = AsyncMock(return_value=mock_response)
            mock_cls.return_value = mock_client

            with pytest.raises(_httpx.HTTPStatusError):
                await fetch_forecast(55.67, 12.57)
