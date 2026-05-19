"""Databehandling med Pandas og NumPy til vejrdata."""

import numpy as np
import pandas as pd

from backend.models.schemas import WeatherDataPoint, WeatherStats


def parse_weather_data(raw: dict) -> list[WeatherDataPoint]:
    """Parser rå Open-Meteo JSON til en liste af WeatherDataPoint.

    Args:
        raw: Rå JSON-dict fra Open-Meteo API.

    Returns:
        Liste af WeatherDataPoint med daglige vejrdata.
    """
    daily = raw.get("daily", {})
    dates: list[str] = daily.get("time", [])
    temp_max: list[float | None] = daily.get("temperature_2m_max", [])
    temp_min: list[float | None] = daily.get("temperature_2m_min", [])
    temp_mean: list[float | None] = daily.get("temperature_2m_mean", [])
    precipitation: list[float | None] = daily.get("precipitation_sum", [])
    windspeed: list[float | None] = daily.get("windspeed_10m_max", [])

    df = pd.DataFrame(
        {
            "date": dates,
            "temperature_max": temp_max,
            "temperature_min": temp_min,
            "temperature_mean": temp_mean,
            "precipitation": precipitation,
            "windspeed_max": windspeed,
        }
    )

    # Rens manglende værdier med lineær interpolation
    numeric_cols = [
        "temperature_max",
        "temperature_min",
        "temperature_mean",
        "precipitation",
        "windspeed_max",
    ]
    df[numeric_cols] = df[numeric_cols].interpolate(method="linear")
    df[numeric_cols] = df[numeric_cols].fillna(0.0)

    return [
        WeatherDataPoint(
            date=str(row["date"]),
            temperature_max=float(row["temperature_max"]),
            temperature_min=float(row["temperature_min"]),
            temperature_mean=float(row["temperature_mean"]),
            precipitation=float(row["precipitation"]),
            windspeed_max=float(row["windspeed_max"]),
        )
        for _, row in df.iterrows()
    ]


def compute_stats(data_points: list[WeatherDataPoint]) -> WeatherStats:
    """Beregner statistik for vejrdata med NumPy.

    Args:
        data_points: Liste af WeatherDataPoint.

    Returns:
        WeatherStats med gennemsnit, std, min, max mm.
    """
    if not data_points:
        return WeatherStats(
            temp_mean=0.0,
            temp_std=0.0,
            temp_max=0.0,
            temp_min=0.0,
            total_precipitation=0.0,
            avg_windspeed=0.0,
        )

    temps = np.array([p.temperature_mean for p in data_points], dtype=float)
    precip = np.array([p.precipitation for p in data_points], dtype=float)
    wind = np.array([p.windspeed_max for p in data_points], dtype=float)

    return WeatherStats(
        temp_mean=float(np.mean(temps)),
        temp_std=float(np.std(temps)),
        temp_max=float(np.max([p.temperature_max for p in data_points])),
        temp_min=float(np.min([p.temperature_min for p in data_points])),
        total_precipitation=float(np.sum(precip)),
        avg_windspeed=float(np.mean(wind)),
    )


def build_weather_summary(
    city: str, data_points: list[WeatherDataPoint], stats: WeatherStats
) -> str:
    """Bygger en tekstlig sammenfatning af vejrdata til LLM-kontekst.

    Args:
        city: Bynavn.
        data_points: Liste af WeatherDataPoint.
        stats: Beregnede statistikker.

    Returns:
        Tekstlig sammenfatning.
    """
    period_start = data_points[0].date if data_points else "?"
    period_end = data_points[-1].date if data_points else "?"

    return (
        f"By: {city}\n"
        f"Periode: {period_start} til {period_end} ({len(data_points)} dage)\n"
        f"Gennemsnitstemperatur: {stats.temp_mean:.1f}°C (std: {stats.temp_std:.1f}°C)\n"
        f"Maks temperatur: {stats.temp_max:.1f}°C\n"
        f"Min temperatur: {stats.temp_min:.1f}°C\n"
        f"Samlet nedbør: {stats.total_precipitation:.1f} mm\n"
        f"Gns. maks vindhastighed: {stats.avg_windspeed:.1f} km/t\n"
    )
