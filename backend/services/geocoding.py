"""Henter koordinater fra Open-Meteo Geocoding API."""

import httpx

from backend.models.schemas import GeoLocation

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"


async def get_coordinates(city: str) -> GeoLocation:
    """Konverterer et bynavn til geografiske koordinater.

    Args:
        city: Bynavnet der skal slås op.

    Returns:
        GeoLocation med by, koordinater og land.

    Raises:
        ValueError: Hvis byen ikke kan findes.
    """
    params: dict[str, str | int] = {
        "name": city,
        "count": 1,
        "language": "da",
        "format": "json",
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(GEOCODING_URL, params=params)
        response.raise_for_status()
        data = response.json()

    results = data.get("results")
    if not results:
        raise ValueError(f"Kunne ikke finde koordinater for '{city}'.")

    first = results[0]
    return GeoLocation(
        city=first.get("name", city),
        latitude=float(first["latitude"]),
        longitude=float(first["longitude"]),
        country=first.get("country", "Ukendt"),
    )
