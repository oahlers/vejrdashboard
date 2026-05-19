"""Pydantic-modeller til request/response-validering."""

from pydantic import BaseModel


class GeoLocation(BaseModel):
    city: str
    latitude: float
    longitude: float
    country: str


class WeatherDataPoint(BaseModel):
    date: str
    temperature_max: float
    temperature_min: float
    temperature_mean: float
    precipitation: float
    windspeed_max: float


class WeatherStats(BaseModel):
    temp_mean: float
    temp_std: float
    temp_max: float
    temp_min: float
    total_precipitation: float
    avg_windspeed: float


class WeatherResponse(BaseModel):
    city: str
    latitude: float
    longitude: float
    data: list[WeatherDataPoint]
    stats: WeatherStats


class ForecastResponse(BaseModel):
    city: str
    latitude: float
    longitude: float
    forecast: list[WeatherDataPoint]


class AskRequest(BaseModel):
    question: str
    city: str
    weather_summary: str


class AskResponse(BaseModel):
    answer: str
