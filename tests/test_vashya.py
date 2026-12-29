from itertools import product

import pytest

from src.compatibility.vedic.vashya import (
    VASHYA_CATEGORIES,
    VASHYA_MATRIX,
    get_vashya,
    calculate_vashya,
)


CATEGORY_LONGITUDES = {
    "Chatushpada": 10,
    "Manava": 70,
    "Jalachara": 100,
    "Vanachara": 130,
    "Keeta": 220,
}


EXPECTED_MATRIX = (
    (2.0, 1.0, 1.0, 0.5, 1.0),
    (1.0, 2.0, 0.5, 0.0, 1.0),
    (1.0, 0.5, 2.0, 1.0, 1.0),
    (0.5, 0.0, 1.0, 2.0, 0.0),
    (1.0, 1.0, 1.0, 0.0, 2.0),
)


@pytest.mark.parametrize(
    "longitude, expected",
    [
        (10, "Chatushpada"),
        (40, "Chatushpada"),
        (70, "Manava"),
        (100, "Jalachara"),
        (130, "Vanachara"),
        (160, "Manava"),
        (190, "Manava"),
        (220, "Keeta"),
        (250, "Manava"),
        (260, "Chatushpada"),
        (280, "Chatushpada"),
        (290, "Jalachara"),
        (310, "Manava"),
        (340, "Jalachara"),
    ]
)
def test_vashya_classification(longitude, expected):
    assert get_vashya(longitude) == expected


@pytest.mark.parametrize(
    "longitude, expected",
    [
        (240, "Manava"),
        (254.999, "Manava"),
        (255, "Chatushpada"),
        (269.999, "Chatushpada"),
        (270, "Chatushpada"),
        (284.999, "Chatushpada"),
        (285, "Jalachara"),
        (299.999, "Jalachara"),
        (300, "Manava"),
        (360, "Chatushpada"),
        (370, "Chatushpada"),
        (-10, "Jalachara"),
    ]
)
def test_longitude_boundaries(longitude, expected):
    assert get_vashya(longitude) == expected


@pytest.mark.parametrize(
    "first, second",
    list(product(CATEGORY_LONGITUDES, repeat=2))
)
def test_all_category_combinations(first, second):
    categories = tuple(CATEGORY_LONGITUDES)

    expected = EXPECTED_MATRIX[
        categories.index(first)
    ][
        categories.index(second)
    ]

    result = calculate_vashya(
        CATEGORY_LONGITUDES[first],
        CATEGORY_LONGITUDES[second]
    )

    assert result.name == "Vashya"
    assert result.maximum == 2
    assert result.score == expected


@pytest.mark.parametrize(
    "first, second",
    list(product(CATEGORY_LONGITUDES, repeat=2))
)
def test_score_symmetry(first, second):
    first_longitude = CATEGORY_LONGITUDES[first]
    second_longitude = CATEGORY_LONGITUDES[second]

    forward = calculate_vashya(
        first_longitude, second_longitude
    )

    reverse = calculate_vashya(
        second_longitude, first_longitude
    )

    assert forward.score == reverse.score


@pytest.mark.parametrize(
    "longitude",
    [float("nan"), float("inf"), float("-inf")]
)
def test_invalid_longitude(longitude):
    with pytest.raises(ValueError):
        get_vashya(longitude)


@pytest.mark.parametrize(
    "longitude",
    list(CATEGORY_LONGITUDES.values())
)
def test_same_category_maximum(longitude):
    result = calculate_vashya(longitude, longitude)
    assert result.score == 2


def test_matrix_dimensions():
    assert len(VASHYA_CATEGORIES) == 5
    assert len(VASHYA_MATRIX) == 5

    for row in VASHYA_MATRIX:
        assert len(row) == 5


def test_matrix_score_range():
    for row in VASHYA_MATRIX:
        for score in row:
            assert 0 <= score <= 2


def test_explanation():
    result = calculate_vashya(10, 70)

    assert "Chatushpada" in result.explanation
    assert "Manava" in result.explanation


def test_research_disclaimer():
    result = calculate_vashya(10, 70)

    assert "Provisional" in result.explanation
    assert "Not a scientifically validated" in result.explanation
