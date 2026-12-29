import pytest

from src.astrology.houses import (
    calculate_houses,
    get_planet_house,
    assign_planets_to_houses,
)


@pytest.mark.parametrize("system", ["whole_sign", "equal"])
def test_house_count(system):
    houses = calculate_houses(45, system)
    assert len(houses) == 12
    assert set(houses) == set(range(1, 13))


@pytest.mark.parametrize("system", ["whole_sign", "equal"])
def test_house_longitude_range(system):
    houses = calculate_houses(350, system)

    for house in houses.values():
        assert 0 <= house.longitude < 360


@pytest.mark.parametrize("system", ["whole_sign", "equal"])
def test_house_spacing(system):
    houses = calculate_houses(45, system)

    for index in range(1, 13):
        next_index = index % 12 + 1

        difference = (
            houses[next_index].longitude
            - houses[index].longitude
        ) % 360

        assert difference == pytest.approx(30)


def test_whole_sign_first_house():
    houses = calculate_houses(45, "whole_sign")

    assert houses[1].longitude == 30
    assert houses[1].sign == "Taurus"


def test_equal_first_house():
    houses = calculate_houses(45, "equal")

    assert houses[1].longitude == 45
    assert houses[1].sign == "Taurus"


@pytest.mark.parametrize("index", range(12))
def test_all_whole_sign_placements(index):
    longitude = (30 + index * 30 + 15) % 360

    assert get_planet_house(
        longitude, 45, "whole_sign"
    ) == index + 1


@pytest.mark.parametrize("index", range(12))
def test_all_equal_house_placements(index):
    longitude = (45 + index * 30 + 15) % 360

    assert get_planet_house(
        longitude, 45, "equal"
    ) == index + 1


@pytest.mark.parametrize(
    "longitude, expected",
    [
        (29.999, 12),
        (30, 1),
        (59.999, 1),
        (60, 2),
        (359.999, 11),
        (360, 12),
        (-1, 11),
    ]
)
def test_house_boundaries(longitude, expected):
    assert get_planet_house(
        longitude, 45, "whole_sign"
    ) == expected


def test_multiple_planet_placements():
    planets = {
        "Sun": 75,
        "Moon": 225,
        "Venus": 120,
        "Mars": 310,
    }

    result = assign_planets_to_houses(planets, 45)

    assert result == {
        "Sun": 2,
        "Moon": 7,
        "Venus": 4,
        "Mars": 10,
    }


def test_empty_planetary_positions():
    assert assign_planets_to_houses({}, 45) == {}


def test_ascendant_normalization():
    assert calculate_houses(405) == calculate_houses(45)


def test_invalid_house_system():
    with pytest.raises(ValueError):
        calculate_houses(45, "invalid")


@pytest.mark.parametrize(
    "longitude",
    [float("nan"), float("inf"), float("-inf")]
)
def test_invalid_ascendant(longitude):
    with pytest.raises(ValueError):
        calculate_houses(longitude)


@pytest.mark.parametrize(
    "longitude",
    [float("nan"), float("inf"), float("-inf")]
)
def test_invalid_planet_longitude(longitude):
    with pytest.raises(ValueError):
        get_planet_house(longitude, 45)
