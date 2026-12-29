import math

import pytest

from src.astrology.planetary_positions import (
    calculate_planetary_positions,
)


REFERENCE_JD = 2451545.0

EXPECTED_OBJECTS = {
    "Sun", "Moon", "Mercury", "Venus",
    "Mars", "Jupiter", "Saturn", "Uranus",
    "Neptune", "Pluto", "Rahu", "Ketu"
}


@pytest.fixture(scope="module")
def sidereal_positions():
    return calculate_planetary_positions(
        REFERENCE_JD, zodiac="sidereal"
    )


@pytest.fixture(scope="module")
def tropical_positions():
    return calculate_planetary_positions(
        REFERENCE_JD, zodiac="tropical"
    )


def test_all_celestial_objects(sidereal_positions):
    assert set(sidereal_positions) == EXPECTED_OBJECTS


def test_longitude_range(sidereal_positions):
    for planet in sidereal_positions.values():
        assert 0 <= planet.longitude < 360


def test_latitude_range(sidereal_positions):
    for planet in sidereal_positions.values():
        assert -90 <= planet.latitude <= 90


def test_finite_values(sidereal_positions):
    for planet in sidereal_positions.values():
        assert math.isfinite(planet.longitude)
        assert math.isfinite(planet.latitude)
        assert math.isfinite(planet.distance)
        assert math.isfinite(planet.speed)


def test_rahu_ketu_opposition(sidereal_positions):
    rahu = sidereal_positions["Rahu"].longitude
    ketu = sidereal_positions["Ketu"].longitude

    assert (ketu - rahu) % 360 == pytest.approx(180)


def test_retrograde_consistency(sidereal_positions):
    for planet in sidereal_positions.values():
        assert planet.retrograde == (planet.speed < 0)


def test_tropical_sidereal_difference(
    tropical_positions, sidereal_positions
):
    difference = (
        tropical_positions["Sun"].longitude
        - sidereal_positions["Sun"].longitude
    ) % 360

    assert 23 < difference < 25


def test_reference_tropical_sun(tropical_positions):
    assert tropical_positions["Sun"].longitude == pytest.approx(
        280.37, rel=0, abs=0.1
    )


def test_reproducibility(sidereal_positions):
    repeated = calculate_planetary_positions(
        REFERENCE_JD, zodiac="sidereal"
    )

    assert repeated == sidereal_positions


def test_planetary_motion(tropical_positions):
    next_day = calculate_planetary_positions(
        REFERENCE_JD + 1, zodiac="tropical"
    )

    movement = (
        next_day["Sun"].longitude
        - tropical_positions["Sun"].longitude
    ) % 360

    assert 0.9 < movement < 1.1


def test_invalid_zodiac():
    with pytest.raises(ValueError):
        calculate_planetary_positions(
            REFERENCE_JD, zodiac="invalid"
        )


@pytest.mark.parametrize(
    "invalid_jd",
    [float("nan"), float("inf"), float("-inf")]
)
def test_invalid_julian_day(invalid_jd):
    with pytest.raises(ValueError):
        calculate_planetary_positions(invalid_jd)
