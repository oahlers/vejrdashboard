"""VejrDashboard — FastAPI backend.

Udstiller REST-endpoints til geocoding, historiske vejrdata,
prognoser og AI-assistenten.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from backend.models.schemas import (
    AskRequest,
    AskResponse,
    ForecastResponse,
    GeoLocation,
    WeatherResponse,
)
from backend.services.geocoding import get_coordinates
from backend.services.llm import ask_llm
from backend.services.weather import fetch_forecast, fetch_historical
from backend.utils.data_processing import (
    compute_stats,
    parse_weather_data,
)

app = FastAPI(
    title="VejrDashboard API",
    description="Backend til interaktivt vejrdata-analyse- og prognoseværktøj.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    """Sundhedstjek-endpoint."""
    return {"status": "ok"}


@app.get("/geocode", response_model=GeoLocation)
async def geocode(city: str = Query(..., description="Bynavnet der skal slås op")) -> GeoLocation:
    """Konverterer et bynavn til geografiske koordinater.

    Args:
        city: Bynavnet der søges på.

    Returns:
        GeoLocation med koordinater og land.
    """
    try:
        return await get_coordinates(city)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Geocoding fejlede: {exc}") from exc


@app.get("/weather/historical", response_model=WeatherResponse)
async def historical_weather(
    city: str = Query(..., description="Bynavn"),
    latitude: float = Query(..., description="Breddegrad"),
    longitude: float = Query(..., description="Længdegrad"),
    start_date: str = Query(..., description="Startdato (YYYY-MM-DD)"),
    end_date: str = Query(..., description="Slutdato (YYYY-MM-DD)"),
) -> WeatherResponse:
    """Henter og behandler historiske vejrdata.

    Args:
        city: Bynavn til metadata.
        latitude: Breddegrad.
        longitude: Længdegrad.
        start_date: Startdato i format YYYY-MM-DD.
        end_date: Slutdato i format YYYY-MM-DD.

    Returns:
        WeatherResponse med daglige data og statistik.
    """
    try:
        raw = await fetch_historical(latitude, longitude, start_date, end_date)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Open-Meteo fejlede: {exc}") from exc

    data_points = parse_weather_data(raw)
    if not data_points:
        raise HTTPException(status_code=404, detail="Ingen vejrdata fundet for den valgte periode.")

    stats = compute_stats(data_points)
    return WeatherResponse(
        city=city,
        latitude=latitude,
        longitude=longitude,
        data=data_points,
        stats=stats,
    )


@app.get("/weather/forecast", response_model=ForecastResponse)
async def forecast_weather(
    city: str = Query(..., description="Bynavn"),
    latitude: float = Query(..., description="Breddegrad"),
    longitude: float = Query(..., description="Længdegrad"),
) -> ForecastResponse:
    """Henter 7-dages vejrprognose.

    Args:
        city: Bynavn til metadata.
        latitude: Breddegrad.
        longitude: Længdegrad.

    Returns:
        ForecastResponse med daglig prognose.
    """
    try:
        raw = await fetch_forecast(latitude, longitude)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Open-Meteo fejlede: {exc}") from exc

    forecast_points = parse_weather_data(raw)
    return ForecastResponse(
        city=city,
        latitude=latitude,
        longitude=longitude,
        forecast=forecast_points,
    )


@app.post("/ask", response_model=AskResponse)
async def ask_assistant(request: AskRequest) -> AskResponse:
    """Stiller et natursprogligt spørgsmål til AI-assistenten.

    Args:
        request: Spørgsmål, bynavn og vejrdatasammenfatning.

    Returns:
        AskResponse med AI-svaret på dansk.
    """
    try:
        answer = await ask_llm(request.question, request.weather_summary)
        return AskResponse(answer=answer)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
