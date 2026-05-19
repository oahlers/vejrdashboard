"""Tests for databehandlingsfunktioner i backend/utils/data_processing.py."""

import pytest

from backend.models.schemas import WeatherDataPoint
from backend.utils.data_processing import (
    build_weather_summary,
    compute_stats,
    parse_weather_data,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def sample_raw_data() -> dict:
    """Eksempel på rå Open-Meteo JSON-respons."""
    return {
        "daily": {
            "time": ["2024-01-01", "2024-01-02", "2024-01-03"],
            "temperature_2m_max": [5.0, 7.0, 3.0],
            "temperature_2m_min": [-1.0, 1.0, -3.0],
            "temperature_2m_mean": [2.0, 4.0, 0.0],
            "precipitation_sum": [0.0, 5.0, 2.5],
            "windspeed_10m_max": [10.0, 15.0, 8.0],
        }
    }


@pytest.fixture
def sample_data_points() -> list[WeatherDataPoint]:
    """Eksempel på WeatherDataPoint-liste."""
    return [
        WeatherDataPoint(
            date="2024-01-01",
            temperature_max=5.0,
            temperature_min=-1.0,
            temperature_mean=2.0,
            precipitation=0.0,
            windspeed_max=10.0,
        ),
        WeatherDataPoint(
            date="2024-01-02",
            temperature_max=7.0,
            temperature_min=1.0,
            temperature_mean=4.0,
            precipitation=5.0,
            windspeed_max=15.0,
        ),
        WeatherDataPoint(
            date="2024-01-03",
            temperature_max=3.0,
            temperature_min=-3.0,
            temperature_mean=0.0,
            precipitation=2.5,
            windspeed_max=8.0,
        ),
    ]


# ---------------------------------------------------------------------------
# Tests: parse_weather_data
# ---------------------------------------------------------------------------

class TestParseWeatherData:
    def test_returns_correct_number_of_points(self, sample_raw_data: dict) -> None:
        result = parse_weather_data(sample_raw_data)
        assert len(result) == 3

    def test_data_points_have_correct_dates(self, sample_raw_data: dict) -> None:
        result = parse_weather_data(sample_raw_data)
        assert result[0].date == "2024-01-01"
        assert result[1].date == "2024-01-02"
        assert result[2].date == "2024-01-03"

    def test_data_points_have_correct_temperatures(self, sample_raw_data: dict) -> None:
        result = parse_weather_data(sample_raw_data)
        assert result[0].temperature_max == pytest.approx(5.0)
        assert result[0].temperature_min == pytest.approx(-1.0)
        assert result[0].temperature_mean == pytest.approx(2.0)

    def test_data_points_have_correct_precipitation(self, sample_raw_data: dict) -> None:
        result = parse_weather_data(sample_raw_data)
        assert result[1].precipitation == pytest.approx(5.0)

    def test_handles_missing_values(self) -> None:
        raw = {
            "daily": {
                "time": ["2024-01-01", "2024-01-02"],
                "temperature_2m_max": [5.0, None],
                "temperature_2m_min": [1.0, None],
                "temperature_2m_mean": [3.0, None],
                "precipitation_sum": [0.0, None],
                "windspeed_10m_max": [10.0, None],
            }
        }
        result = parse_weather_data(raw)
        assert len(result) == 2
        # Interpolation eller fillna skal håndtere None
        assert result[1].temperature_max is not None

    def test_returns_empty_list_for_empty_data(self) -> None:
        result = parse_weather_data({"daily": {}})
        assert result == []

    def test_returns_weather_data_point_instances(self, sample_raw_data: dict) -> None:
        result = parse_weather_data(sample_raw_data)
        assert all(isinstance(p, WeatherDataPoint) for p in result)


# ---------------------------------------------------------------------------
# Tests: compute_stats
# ---------------------------------------------------------------------------

class TestComputeStats:
    def test_temp_mean(self, sample_data_points: list[WeatherDataPoint]) -> None:
        stats = compute_stats(sample_data_points)
        # (2.0 + 4.0 + 0.0) / 3 = 2.0
        assert stats.temp_mean == pytest.approx(2.0)

    def test_temp_max(self, sample_data_points: list[WeatherDataPoint]) -> None:
        stats = compute_stats(sample_data_points)
        assert stats.temp_max == pytest.approx(7.0)

    def test_temp_min(self, sample_data_points: list[WeatherDataPoint]) -> None:
        stats = compute_stats(sample_data_points)
        assert stats.temp_min == pytest.approx(-3.0)

    def test_total_precipitation(self, sample_data_points: list[WeatherDataPoint]) -> None:
        stats = compute_stats(sample_data_points)
        assert stats.total_precipitation == pytest.approx(7.5)

    def test_avg_windspeed(self, sample_data_points: list[WeatherDataPoint]) -> None:
        stats = compute_stats(sample_data_points)
        expected = (10.0 + 15.0 + 8.0) / 3
        assert stats.avg_windspeed == pytest.approx(expected)

    def test_temp_std_positive(self, sample_data_points: list[WeatherDataPoint]) -> None:
        stats = compute_stats(sample_data_points)
        assert stats.temp_std >= 0.0

    def test_empty_list_returns_zeroed_stats(self) -> None:
        stats = compute_stats([])
        assert stats.temp_mean == 0.0
        assert stats.total_precipitation == 0.0


# ---------------------------------------------------------------------------
# Tests: build_weather_summary
# ---------------------------------------------------------------------------

class TestBuildWeatherSummary:
    def test_includes_city_name(
        self, sample_data_points: list[WeatherDataPoint]
    ) -> None:
        from backend.models.schemas import WeatherStats
        stats = WeatherStats(
            temp_mean=2.0, temp_std=1.5, temp_max=7.0,
            temp_min=-3.0, total_precipitation=7.5, avg_windspeed=11.0,
        )
        summary = build_weather_summary("København", sample_data_points, stats)
        assert "København" in summary

    def test_includes_period_dates(
        self, sample_data_points: list[WeatherDataPoint]
    ) -> None:
        from backend.models.schemas import WeatherStats
        stats = WeatherStats(
            temp_mean=2.0, temp_std=1.5, temp_max=7.0,
            temp_min=-3.0, total_precipitation=7.5, avg_windspeed=11.0,
        )
        summary = build_weather_summary("Test", sample_data_points, stats)
        assert "2024-01-01" in summary
        assert "2024-01-03" in summary

    def test_returns_string(
        self, sample_data_points: list[WeatherDataPoint]
    ) -> None:
        from backend.models.schemas import WeatherStats
        stats = WeatherStats(
            temp_mean=2.0, temp_std=1.5, temp_max=7.0,
            temp_min=-3.0, total_precipitation=7.5, avg_windspeed=11.0,
        )
        result = build_weather_summary("Test", sample_data_points, stats)
        assert isinstance(result, str)
        assert len(result) > 0
