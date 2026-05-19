"""Henter historiske vejrdata og prognoser fra Open-Meteo API."""

import httpx

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"

DAILY_VARIABLES = [
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "precipitation_sum",
    "windspeed_10m_max",
]


async def fetch_historical(
    latitude: float,
    longitude: float,
    start_date: str,
    end_date: str,
) -> dict:
    """Henter historiske vejrdata fra Open-Meteo Archive API.

    Args:
        latitude: Breddegrad.
        longitude: Længdegrad.
        start_date: Startdato i format YYYY-MM-DD.
        end_date: Slutdato i format YYYY-MM-DD.

    Returns:
        Rå JSON-respons fra Open-Meteo.

    Raises:
        httpx.HTTPStatusError: Ved HTTP-fejl.
    """
    params: dict[str, str | list[str]] = {
        "latitude": str(latitude),
        "longitude": str(longitude),
        "start_date": start_date,
        "end_date": end_date,
        "daily": DAILY_VARIABLES,
        "timezone": "Europe/Copenhagen",
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(ARCHIVE_URL, params=params)
        response.raise_for_status()
        return response.json()


async def fetch_forecast(latitude: float, longitude: float) -> dict:
    """Henter 7-dages vejrprognose fra Open-Meteo.

    Args:
        latitude: Breddegrad.
        longitude: Længdegrad.

    Returns:
        Rå JSON-respons fra Open-Meteo.

    Raises:
        httpx.HTTPStatusError: Ved HTTP-fejl.
    """
    params: dict[str, str | int | list[str]] = {
        "latitude": str(latitude),
        "longitude": str(longitude),
        "daily": DAILY_VARIABLES,
        "forecast_days": 7,
        "timezone": "Europe/Copenhagen",
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(WEATHER_URL, params=params)
        response.raise_for_status()
        return response.json()
