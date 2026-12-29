import pytest

from src.astrology.aspects import (
    angular_separation,
    calculate_aspect,
    calculate_chart_aspects,
    calculate_synastry_aspects,
)


@pytest.mark.parametrize(
    "first, second, expected",
    [
        (0, 0, 0),
        (0, 60, 60),
        (0, 90, 90),
        (0, 180, 180),
        (350, 10, 20),
        (10, 350, 20),
        (360, 0, 0),
        (-30, 30, 60),
        (720, 90, 90),
    ]
)
def test_angular_separation(first, second, expected):
    assert angular_separation(
        first, second
    ) == pytest.approx(expected)


@pytest.mark.parametrize(
    "angle, expected",
    [
        (0, "Conjunction"),
        (60, "Sextile"),
        (90, "Square"),
        (120, "Trine"),
        (180, "Opposition"),
    ]
)
def test_major_aspects(angle, expected):
    result = calculate_aspect(
        "Sun", 0, "Moon", angle
    )

    assert result is not None
    assert result.aspect == expected
    assert result.orb == pytest.approx(0)
    assert result.strength == pytest.approx(1)


@pytest.mark.parametrize(
    "angle",
    [20, 45, 75, 105, 150]
)
def test_no_major_aspect(angle):
    assert calculate_aspect(
        "Sun", 0, "Moon", angle
    ) is None


@pytest.mark.parametrize(
    "angle, expected",
    [
        (8, "Conjunction"),
        (56, "Sextile"),
        (64, "Sextile"),
        (84, "Square"),
        (96, "Square"),
        (114, "Trine"),
        (126, "Trine"),
        (172, "Opposition"),
    ]
)
def test_orb_boundaries(angle, expected):
    result = calculate_aspect(
        "Sun", 0, "Moon", angle
    )

    assert result is not None
    assert result.aspect == expected
    assert result.strength == pytest.approx(0)


def test_aspect_strength():
    result = calculate_aspect(
        "Sun", 0, "Moon", 118
    )

    assert result.orb == pytest.approx(2)
    assert result.strength == pytest.approx(2 / 3)


def test_aspect_symmetry():
    first = calculate_aspect(
        "Sun", 10, "Moon", 130
    )

    second = calculate_aspect(
        "Moon", 130, "Sun", 10
    )

    assert first.aspect == second.aspect
    assert first.strength == second.strength
    assert first.separation == second.separation


def test_chart_aspects():
    chart = {
        "Sun": 0,
        "Moon": 120,
        "Venus": 60,
    }

    results = calculate_chart_aspects(chart)

    assert len(results) == 3

    assert sorted(
        result.aspect for result in results
    ) == ["Sextile", "Sextile", "Trine"]


def test_synastry_aspects():
    first_chart = {
        "Sun": 0,
        "Moon": 90,
    }

    second_chart = {
        "Venus": 120,
        "Mars": 180,
    }

    results = calculate_synastry_aspects(
        first_chart, second_chart
    )

    assert len(results) == 3

    assert sorted(
        result.aspect for result in results
    ) == ["Opposition", "Square", "Trine"]


def test_empty_chart():
    assert calculate_chart_aspects({}) == []


def test_single_planet_chart():
    assert calculate_chart_aspects(
        {"Sun": 0}
    ) == []


def test_empty_synastry():
    assert calculate_synastry_aspects(
        {}, {"Moon": 120}
    ) == []


@pytest.mark.parametrize(
    "longitude",
    [float("nan"), float("inf"), float("-inf")]
)
def test_invalid_longitude(longitude):
    with pytest.raises(ValueError):
        angular_separation(longitude, 0)

    with pytest.raises(ValueError):
        angular_separation(0, longitude)
