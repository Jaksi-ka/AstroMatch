import pytest

from src.astrology.zodiac import (
    get_zodiac_position,
    get_zodiac_sign,
)


@pytest.mark.parametrize(
    "longitude, expected",
    [
        (0, "Aries"),
        (30, "Taurus"),
        (60, "Gemini"),
        (90, "Cancer"),
        (120, "Leo"),
        (150, "Virgo"),
        (180, "Libra"),
        (210, "Scorpio"),
        (240, "Sagittarius"),
        (270, "Capricorn"),
        (300, "Aquarius"),
        (330, "Pisces"),
    ]
)
def test_all_zodiac_signs(longitude, expected):
    assert get_zodiac_sign(longitude) == expected


@pytest.mark.parametrize(
    "longitude, expected",
    [
        (29.999, "Aries"),
        (30.001, "Taurus"),
        (359.999, "Pisces"),
        (360, "Aries"),
        (390, "Taurus"),
        (-30, "Pisces"),
    ]
)
def test_zodiac_boundaries(longitude, expected):
    assert get_zodiac_sign(longitude) == expected


@pytest.mark.parametrize(
    "longitude, expected",
    [
        (15, "Fire"),
        (45, "Earth"),
        (75, "Air"),
        (105, "Water"),
    ]
)
def test_zodiac_elements(longitude, expected):
    assert get_zodiac_position(longitude).element == expected


@pytest.mark.parametrize(
    "longitude, expected",
    [
        (15, "Cardinal"),
        (45, "Fixed"),
        (75, "Mutable"),
    ]
)
def test_zodiac_modalities(longitude, expected):
    assert get_zodiac_position(longitude).modality == expected


def test_degree_within_sign():
    result = get_zodiac_position(225)
    assert result.sign == "Scorpio"
    assert result.degree_in_sign == pytest.approx(15)


def test_sign_index():
    assert get_zodiac_position(225).sign_index == 7


def test_normalized_longitude():
    assert get_zodiac_position(405).longitude == 45


@pytest.mark.parametrize(
    "longitude",
    [float("nan"), float("inf"), float("-inf")]
)
def test_invalid_longitude(longitude):
    with pytest.raises(ValueError):
        get_zodiac_position(longitude)
