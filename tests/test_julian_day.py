from datetime import datetime, timezone, timedelta

import pytest

from src.astrology.julian_day import datetime_to_julian_day


@pytest.mark.parametrize(
    "timestamp, expected",
    [
        (datetime(2000, 1, 1, 12, tzinfo=timezone.utc), 2451545.0),
        (datetime(2000, 1, 1, 0, tzinfo=timezone.utc), 2451544.5),
        (datetime(1970, 1, 1, 0, tzinfo=timezone.utc), 2440587.5),
        (datetime(1900, 1, 1, 0, tzinfo=timezone.utc), 2415020.5),
    ]
)
def test_reference_julian_dates(timestamp, expected):
    assert datetime_to_julian_day(timestamp) == pytest.approx(
        expected, rel=0, abs=1e-8
    )


def test_one_day_difference():
    first = datetime(2025, 1, 1, tzinfo=timezone.utc)
    second = first + timedelta(days=1)

    difference = (
        datetime_to_julian_day(second)
        - datetime_to_julian_day(first)
    )

    assert difference == pytest.approx(1.0)


def test_six_hour_difference():
    first = datetime(2025, 1, 1, tzinfo=timezone.utc)
    second = first + timedelta(hours=6)

    difference = (
        datetime_to_julian_day(second)
        - datetime_to_julian_day(first)
    )

    assert difference == pytest.approx(0.25)


def test_timezone_equivalence():
    utc_time = datetime(
        2000, 1, 1, 12, tzinfo=timezone.utc
    )

    local_time = utc_time.astimezone(
        timezone(timedelta(hours=5, minutes=30))
    )

    assert datetime_to_julian_day(local_time) == pytest.approx(
        datetime_to_julian_day(utc_time), rel=0, abs=1e-8
    )


def test_naive_datetime_rejected():
    with pytest.raises(ValueError, match="Timezone-aware"):
        datetime_to_julian_day(datetime(2000, 1, 1))


def test_leap_year_transition():
    first = datetime(2024, 2, 28, tzinfo=timezone.utc)
    second = datetime(2024, 3, 1, tzinfo=timezone.utc)

    difference = (
        datetime_to_julian_day(second)
        - datetime_to_julian_day(first)
    )

    assert difference == pytest.approx(2.0)
