"""Tests for geocoding-service med mock af HTTP-kald."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from backend.services.geocoding import get_coordinates


def _make_mock_client(json_response: dict) -> AsyncMock:
    """Hjælpefunktion der bygger en mock httpx.AsyncClient."""
    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = json_response

    mock_client = AsyncMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    mock_client.get = AsyncMock(return_value=mock_response)
    return mock_client


class TestGetCoordinates:
    async def test_returns_geolocation_for_valid_city(self) -> None:
        json_response = {
            "results": [
                {
                    "name": "København",
                    "latitude": 55.6761,
                    "longitude": 12.5683,
                    "country": "Danmark",
                }
            ]
        }
        with patch("backend.services.geocoding.httpx.AsyncClient") as mock_cls:
            mock_cls.return_value = _make_mock_client(json_response)
            result = await get_coordinates("København")

        assert result.city == "København"
        assert result.latitude == pytest.approx(55.6761)
        assert result.longitude == pytest.approx(12.5683)
        assert result.country == "Danmark"

    async def test_raises_value_error_for_unknown_city(self) -> None:
        with patch("backend.services.geocoding.httpx.AsyncClient") as mock_cls:
            mock_cls.return_value = _make_mock_client({})
            with pytest.raises(ValueError, match="Kunne ikke finde koordinater"):
                await get_coordinates("XYZByderIkkeFindes")

    async def test_raises_value_error_for_empty_results(self) -> None:
        with patch("backend.services.geocoding.httpx.AsyncClient") as mock_cls:
            mock_cls.return_value = _make_mock_client({"results": []})
            with pytest.raises(ValueError):
                await get_coordinates("Ingensteds")
