from datetime import date, time
from types import SimpleNamespace

import pytest

from src.birth_profile import BirthProfile
from src.astrology.birth_chart import generate_birth_chart


@pytest.fixture
def profile():
    return BirthProfile(
        name="Demo User",
        birth_date=date(2000, 1, 1),
        birth_time=time(10, 30),
        birthplace="Colombo, Sri Lanka"
    )


@pytest.fixture(autouse=True)
def mock_geocoding(monkeypatch):
    location = SimpleNamespace(
        latitude=6.9271,
        longitude=79.8612,
        address="Colombo, Sri Lanka"
    )

    monkeypatch.setattr(
        "src.astrology.birth_chart.get_birth_location",
        lambda birthplace: location
    )


@pytest.fixture
def sidereal_chart(profile):
    return generate_birth_chart(profile)


@pytest.fixture
def tropical_chart(profile):
    return generate_birth_chart(
        profile, zodiac="tropical"
    )


def test_profile_name(sidereal_chart):
    assert sidereal_chart.name == "Demo User"


def test_timezone_detection(sidereal_chart):
    assert sidereal_chart.timezone == "Asia/Colombo"


def test_birth_coordinates(sidereal_chart):
    assert sidereal_chart.latitude == pytest.approx(6.9271)
    assert sidereal_chart.longitude == pytest.approx(79.8612)


def test_historical_julian_day(sidereal_chart):
    assert sidereal_chart.julian_day == pytest.approx(
        2451544.6875, rel=0, abs=1e-7
    )


def test_planet_count(sidereal_chart):
    assert len(sidereal_chart.planets) == 12


def test_zodiac_position_count(sidereal_chart):
    assert len(sidereal_chart.zodiac_positions) == 12


def test_nakshatra_count(sidereal_chart):
    assert len(sidereal_chart.nakshatras) == 12


def test_tropical_nakshatras(tropical_chart):
    assert tropical_chart.nakshatras == {}


def test_house_count(sidereal_chart):
    assert len(sidereal_chart.houses) == 12


def test_planetary_house_assignments(sidereal_chart):
    assert len(sidereal_chart.planetary_houses) == 12

    for house in sidereal_chart.planetary_houses.values():
        assert 1 <= house <= 12


def test_ascendant_range(sidereal_chart):
    assert 0 <= sidereal_chart.ascendant.longitude < 360


def test_planetary_aspects(sidereal_chart):
    for aspect in sidereal_chart.aspects:
        assert 0 <= aspect.separation <= 180
        assert 0 <= aspect.strength <= 1
        assert aspect.planet_one != aspect.planet_two


def test_zodiac_system_difference(
    sidereal_chart, tropical_chart
):
    difference = (
        tropical_chart.planets["Sun"].longitude
        - sidereal_chart.planets["Sun"].longitude
    ) % 360

    assert 23 < difference < 25


def test_equal_house_system(profile):
    chart = generate_birth_chart(
        profile, house_system="equal"
    )

    assert chart.house_system == "equal"
    assert chart.houses[1].longitude == pytest.approx(
        chart.ascendant.longitude
    )


def test_reproducibility(profile):
    assert generate_birth_chart(
        profile
    ) == generate_birth_chart(profile)


def test_missing_birth_time():
    profile = BirthProfile(
        name="Demo User",
        birth_date=date(2000, 1, 1),
        birth_time=None,
        birthplace="Colombo, Sri Lanka"
    )

    with pytest.raises(ValueError, match="Birth time"):
        generate_birth_chart(profile)


def test_invalid_zodiac(profile):
    with pytest.raises(ValueError):
        generate_birth_chart(profile, zodiac="invalid")


def test_invalid_house_system(profile):
    with pytest.raises(ValueError):
        generate_birth_chart(
            profile, house_system="invalid"
        )


def test_geocoding_failure(profile, monkeypatch):
    def unavailable(birthplace):
        raise ValueError("Location not found")

    monkeypatch.setattr(
        "src.astrology.birth_chart.get_birth_location",
        unavailable
    )

    with pytest.raises(ValueError, match="Location not found"):
        generate_birth_chart(profile)
