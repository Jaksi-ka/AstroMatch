from itertools import product

import pytest

from src.compatibility.western.elements import (
    ELEMENT_GROUPS,
    ELEMENT_BY_SIGN,
    ELEMENT_MATRIX,
    ElementCompatibility,
    get_element,
    classify_element_score,
    calculate_element_compatibility,
    calculate_element_compatibility_from_longitudes,
)


EXPECTED_ELEMENTS = {
    "Aries": "Fire",
    "Taurus": "Earth",
    "Gemini": "Air",
    "Cancer": "Water",
    "Leo": "Fire",
    "Virgo": "Earth",
    "Libra": "Air",
    "Scorpio": "Water",
    "Sagittarius": "Fire",
    "Capricorn": "Earth",
    "Aquarius": "Air",
    "Pisces": "Water",
}


EXPECTED_SCORES = {
    ("Fire", "Fire"): 100,
    ("Fire", "Earth"): 50,
    ("Fire", "Air"): 90,
    ("Fire", "Water"): 40,

    ("Earth", "Fire"): 50,
    ("Earth", "Earth"): 100,
    ("Earth", "Air"): 40,
    ("Earth", "Water"): 90,

    ("Air", "Fire"): 90,
    ("Air", "Earth"): 40,
    ("Air", "Air"): 100,
    ("Air", "Water"): 50,

    ("Water", "Fire"): 40,
    ("Water", "Earth"): 90,
    ("Water", "Air"): 50,
    ("Water", "Water"): 100,
}


@pytest.mark.parametrize(
    "sign, element",
    list(EXPECTED_ELEMENTS.items())
)
def test_element_classification(sign, element):
    assert get_element(sign) == element


@pytest.mark.parametrize(
    "first, second",
    list(product(EXPECTED_ELEMENTS, repeat=2))
)
def test_all_zodiac_combinations(first, second):
    first_element = EXPECTED_ELEMENTS[first]
    second_element = EXPECTED_ELEMENTS[second]

    expected = EXPECTED_SCORES[
        (first_element, second_element)
    ]

    result = calculate_element_compatibility(
        first, second
    )

    reverse = calculate_element_compatibility(
        second, first
    )

    assert isinstance(result, ElementCompatibility)
    assert result.first_sign == first
    assert result.second_sign == second
    assert result.first_element == first_element
    assert result.second_element == second_element
    assert result.score == expected
    assert result.maximum == 100
    assert result.score == reverse.score
    assert 0 <= result.score <= 100


@pytest.mark.parametrize(
    "score, expected",
    [
        (0, "Low symbolic alignment"),
        (40, "Low symbolic alignment"),
        (49.99, "Low symbolic alignment"),
        (50, "Moderate symbolic alignment"),
        (70, "Moderate symbolic alignment"),
        (89.99, "Moderate symbolic alignment"),
        (90, "High symbolic alignment"),
        (100, "High symbolic alignment"),
    ]
)
def test_score_classification(score, expected):
    assert classify_element_score(score) == expected


@pytest.mark.parametrize(
    "invalid",
    [
        -1,
        101,
        float("nan"),
        float("inf"),
        float("-inf"),
    ]
)
def test_invalid_score(invalid):
    with pytest.raises(ValueError):
        classify_element_score(invalid)


@pytest.mark.parametrize(
    "sign",
    ["aries", "ARIES", " Aries ", "aRiEs"]
)
def test_input_normalization(sign):
    assert get_element(sign) == "Fire"


@pytest.mark.parametrize(
    "invalid",
    ["", "Unknown", None, 123, []]
)
def test_invalid_zodiac_sign(invalid):
    with pytest.raises(ValueError):
        get_element(invalid)


@pytest.mark.parametrize(
    "first, second, expected",
    [
        (5, 125, 100),
        (5, 65, 90),
        (5, 95, 40),
        (35, 215, 90),
        (35, 305, 40),
        (0, 30, 50),
        (360, 60, 90),
        (-30, 90, 100),
    ]
)
def test_longitude_compatibility(
    first, second, expected
):
    result = (
        calculate_element_compatibility_from_longitudes(
            first, second
        )
    )

    assert result.score == expected


@pytest.mark.parametrize(
    "invalid",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ]
)
def test_invalid_longitude(invalid):
    with pytest.raises(ValueError):
        calculate_element_compatibility_from_longitudes(
            invalid, 45
        )


def test_element_group_sizes():
    assert len(ELEMENT_GROUPS) == 4

    for signs in ELEMENT_GROUPS.values():
        assert len(signs) == 3


def test_complete_zodiac_coverage():
    assert len(ELEMENT_BY_SIGN) == 12
    assert dict(ELEMENT_BY_SIGN) == EXPECTED_ELEMENTS


def test_matrix_symmetry():
    assert len(ELEMENT_MATRIX) == 4

    for i in range(4):
        assert len(ELEMENT_MATRIX[i]) == 4

        for j in range(4):
            assert (
                ELEMENT_MATRIX[i][j]
                == ELEMENT_MATRIX[j][i]
            )


def test_matrix_diagonal():
    for i in range(4):
        assert ELEMENT_MATRIX[i][i] == 100


def test_score_distribution():
    scores = [
        calculate_element_compatibility(
            first, second
        ).score
        for first, second in product(
            EXPECTED_ELEMENTS, repeat=2
        )
    ]

    assert len(scores) == 144
    assert scores.count(100) == 36
    assert scores.count(90) == 36
    assert scores.count(50) == 36
    assert scores.count(40) == 36


def test_immutable_mapping():
    with pytest.raises(TypeError):
        ELEMENT_BY_SIGN["Aries"] = "Water"


def test_explanation():
    result = calculate_element_compatibility(
        "Aries", "Gemini"
    )

    assert "Fire" in result.explanation
    assert "Air" in result.explanation
    assert "90/100" in result.explanation


def test_research_disclaimer():
    result = calculate_element_compatibility(
        "Aries", "Leo"
    )

    assert "not a scientifically" in (
        result.explanation.lower()
    )


def test_repeatability():
    first = calculate_element_compatibility(
        "Aries", "Gemini"
    )

    second = calculate_element_compatibility(
        "Aries", "Gemini"
    )

    assert first == second
