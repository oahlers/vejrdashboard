"""Tests for geocoding-service med mock af HTTP-kald."""

import pytest
import httpx
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock, patch

from backend.services.geocoding import get_coordinates


class TestGetCoordinates:
    @pytest.mark.asyncio
    async def test_returns_geolocation_for_valid_city(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "results": [
                {
                    "name": "København",
                    "latitude": 55.6761,
                    "longitude": 12.5683,
                    "country": "Danmark",
                }
            ]
        }
        mock_response.raise_for_status = MagicMock()

        with patch("backend.services.geocoding.httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.get = MagicMock(return_value=mock_response)
            mock_client_cls.return_value = mock_client

            result = await get_coordinates("København")

        assert result.city == "København"
        assert result.latitude == pytest.approx(55.6761)
        assert result.longitude == pytest.approx(12.5683)
        assert result.country == "Danmark"

    @pytest.mark.asyncio
    async def test_raises_value_error_for_unknown_city(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {}
        mock_response.raise_for_status = MagicMock()

        with patch("backend.services.geocoding.httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.get = MagicMock(return_value=mock_response)
            mock_client_cls.return_value = mock_client

            with pytest.raises(ValueError, match="Kunne ikke finde koordinater"):
                await get_coordinates("XYZByderIkkeFindes")

    @pytest.mark.asyncio
    async def test_raises_value_error_for_empty_results(self) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"results": []}
        mock_response.raise_for_status = MagicMock()

        with patch("backend.services.geocoding.httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.get = MagicMock(return_value=mock_response)
            mock_client_cls.return_value = mock_client

            with pytest.raises(ValueError):
                await get_coordinates("Ingensteds")
