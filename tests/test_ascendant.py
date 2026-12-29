import math

import pytest

from src.astrology.ascendant import calculate_ascendant


REFERENCE_JD = 2451545.0
LATITUDE = 6.9271
LONGITUDE = 79.8612


@pytest.mark.parametrize("zodiac", ["sidereal", "tropical"])
def test_ascendant_longitude_range(zodiac):
    result = calculate_ascendant(
        REFERENCE_JD, LATITUDE, LONGITUDE, zodiac
    )

    assert 0 <= result.longitude < 360
    assert 0 <= result.degree_in_sign < 30
    assert math.isfinite(result.longitude)
    assert result.zodiac == zodiac


@pytest.mark.parametrize(
    "latitude, longitude",
    [
        (6.9271, 79.8612),
        (40.7128, -74.0060),
        (51.5074, -0.1278),
        (35.6762, 139.6503),
        (-33.8688, 151.2093),
        (0, 0),
    ]
)
def test_global_locations(latitude, longitude):
    result = calculate_ascendant(
        REFERENCE_JD, latitude, longitude
    )

    assert 0 <= result.longitude < 360


def test_sidereal_tropical_difference():
    sidereal = calculate_ascendant(
        REFERENCE_JD, LATITUDE, LONGITUDE, "sidereal"
    )

    tropical = calculate_ascendant(
        REFERENCE_JD, LATITUDE, LONGITUDE, "tropical"
    )

    difference = (
        tropical.longitude - sidereal.longitude
    ) % 360

    assert 23 < difference < 25


def test_birth_time_sensitivity():
    first = calculate_ascendant(
        REFERENCE_JD, LATITUDE, LONGITUDE
    )

    second = calculate_ascendant(
        REFERENCE_JD + 2 / 24, LATITUDE, LONGITUDE
    )

    assert first.longitude != pytest.approx(second.longitude)


def test_location_sensitivity():
    first = calculate_ascendant(
        REFERENCE_JD, LATITUDE, LONGITUDE
    )

    second = calculate_ascendant(
        REFERENCE_JD, LATITUDE, LONGITUDE + 30
    )

    assert first.longitude != pytest.approx(second.longitude)


def test_reproducibility():
    first = calculate_ascendant(
        REFERENCE_JD, LATITUDE, LONGITUDE
    )

    second = calculate_ascendant(
        REFERENCE_JD, LATITUDE, LONGITUDE
    )

    assert first == second


@pytest.mark.parametrize(
    "latitude",
    [-91, 91, -90, 90, float("nan"), float("inf")]
)
def test_invalid_latitude(latitude):
    with pytest.raises(ValueError):
        calculate_ascendant(
            REFERENCE_JD, latitude, LONGITUDE
        )


@pytest.mark.parametrize(
    "longitude",
    [-181, 181, float("nan"), float("inf")]
)
def test_invalid_longitude(longitude):
    with pytest.raises(ValueError):
        calculate_ascendant(
            REFERENCE_JD, LATITUDE, longitude
        )


@pytest.mark.parametrize(
    "julian_day",
    [float("nan"), float("inf"), float("-inf")]
)
def test_invalid_julian_day(julian_day):
    with pytest.raises(ValueError):
        calculate_ascendant(
            julian_day, LATITUDE, LONGITUDE
        )


def test_invalid_zodiac():
    with pytest.raises(ValueError):
        calculate_ascendant(
            REFERENCE_JD, LATITUDE, LONGITUDE, "invalid"
        )
