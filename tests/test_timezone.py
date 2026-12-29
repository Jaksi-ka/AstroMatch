from datetime import date, time, datetime, timezone

import pytest
from zoneinfo import ZoneInfoNotFoundError

from src.astrology.timezone import (
    detect_timezone,
    convert_to_utc,
)


def test_colombo_timezone():
    assert detect_timezone(
        6.9271, 79.8612
    ) == "Asia/Colombo"


def test_new_york_timezone():
    assert detect_timezone(
        40.7128, -74.0060
    ) == "America/New_York"


def test_invalid_latitude():
    with pytest.raises(ValueError):
        detect_timezone(100, 79.8612)


def test_invalid_longitude():
    with pytest.raises(ValueError):
        detect_timezone(6.9271, 200)


def test_historical_sri_lanka_timezone():
    result = convert_to_utc(
        date(2000, 6, 15),
        time(8, 30),
        "Asia/Colombo"
    )

    assert result == datetime(
        2000, 6, 15, 2, 30,
        tzinfo=timezone.utc
    )


def test_modern_sri_lanka_timezone():
    result = convert_to_utc(
        date(2025, 6, 15),
        time(8, 30),
        "Asia/Colombo"
    )

    assert result == datetime(
        2025, 6, 15, 3, 0,
        tzinfo=timezone.utc
    )


def test_new_york_summer_timezone():
    result = convert_to_utc(
        date(2025, 7, 1),
        time(12, 0),
        "America/New_York"
    )

    assert result.hour == 16


def test_new_york_winter_timezone():
    result = convert_to_utc(
        date(2025, 1, 1),
        time(12, 0),
        "America/New_York"
    )

    assert result.hour == 17


def test_ambiguous_local_time():
    with pytest.raises(ValueError, match="Ambiguous"):
        convert_to_utc(
            date(2025, 11, 2),
            time(1, 30),
            "America/New_York"
        )


def test_nonexistent_local_time():
    with pytest.raises(ValueError, match="Nonexistent"):
        convert_to_utc(
            date(2025, 3, 9),
            time(2, 30),
            "America/New_York"
        )


def test_missing_birth_time():
    with pytest.raises(ValueError):
        convert_to_utc(
            date(2000, 6, 15),
            None,
            "Asia/Colombo"
        )


def test_invalid_timezone():
    with pytest.raises(ZoneInfoNotFoundError):
        convert_to_utc(
            date(2000, 6, 15),
            time(8, 30),
            "Invalid/Timezone"
        )
