from itertools import product

import pytest

from src.compatibility.western.modalities import (
    MODALITY_GROUPS,
    MODALITY_BY_SIGN,
    MODALITY_MATRIX,
    ModalityCompatibility,
    get_modality,
    classify_modality_score,
    calculate_modality_compatibility,
    calculate_modality_compatibility_from_longitudes,
)


EXPECTED_MODALITIES = {
    "Aries": "Cardinal",
    "Taurus": "Fixed",
    "Gemini": "Mutable",
    "Cancer": "Cardinal",
    "Leo": "Fixed",
    "Virgo": "Mutable",
    "Libra": "Cardinal",
    "Scorpio": "Fixed",
    "Sagittarius": "Mutable",
    "Capricorn": "Cardinal",
    "Aquarius": "Fixed",
    "Pisces": "Mutable",
}


EXPECTED_SCORES = {
    ("Cardinal", "Cardinal"): 70,
    ("Cardinal", "Fixed"): 75,
    ("Cardinal", "Mutable"): 90,
    ("Fixed", "Cardinal"): 75,
    ("Fixed", "Fixed"): 70,
    ("Fixed", "Mutable"): 85,
    ("Mutable", "Cardinal"): 90,
    ("Mutable", "Fixed"): 85,
    ("Mutable", "Mutable"): 80,
}


@pytest.mark.parametrize(
    "sign, modality",
    list(EXPECTED_MODALITIES.items())
)
def test_modality_classification(sign, modality):
    assert get_modality(sign) == modality


@pytest.mark.parametrize(
    "first, second",
    list(product(EXPECTED_MODALITIES, repeat=2))
)
def test_all_zodiac_combinations(first, second):
    first_modality = EXPECTED_MODALITIES[first]
    second_modality = EXPECTED_MODALITIES[second]

    expected = EXPECTED_SCORES[
        (first_modality, second_modality)
    ]

    result = calculate_modality_compatibility(
        first, second
    )

    reverse = calculate_modality_compatibility(
        second, first
    )

    assert isinstance(result, ModalityCompatibility)
    assert result.first_sign == first
    assert result.second_sign == second
    assert result.first_modality == first_modality
    assert result.second_modality == second_modality
    assert result.score == expected
    assert result.maximum == 100
    assert result.score == reverse.score
    assert 0 <= result.score <= 100


@pytest.mark.parametrize(
    "score, expected",
    [
        (0, "Low symbolic alignment"),
        (50, "Low symbolic alignment"),
        (69.99, "Low symbolic alignment"),
        (70, "Moderate symbolic alignment"),
        (80, "Moderate symbolic alignment"),
        (84.99, "Moderate symbolic alignment"),
        (85, "High symbolic alignment"),
        (100, "High symbolic alignment"),
    ]
)
def test_score_classification(score, expected):
    assert classify_modality_score(score) == expected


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
        classify_modality_score(invalid)


@pytest.mark.parametrize(
    "sign",
    ["aries", "ARIES", " Aries ", "aRiEs"]
)
def test_input_normalization(sign):
    assert get_modality(sign) == "Cardinal"


@pytest.mark.parametrize(
    "invalid",
    ["", "Unknown", None, 123, []]
)
def test_invalid_zodiac_sign(invalid):
    with pytest.raises(ValueError):
        get_modality(invalid)


@pytest.mark.parametrize(
    "first, second, expected",
    [
        (5, 95, 70),
        (5, 35, 75),
        (5, 65, 90),
        (35, 215, 70),
        (35, 155, 85),
        (65, 335, 80),
        (360, 60, 90),
        (-30, 90, 90),
    ]
)
def test_longitude_compatibility(
    first, second, expected
):
    result = (
        calculate_modality_compatibility_from_longitudes(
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
        calculate_modality_compatibility_from_longitudes(
            invalid, 45
        )


def test_group_sizes():
    assert len(MODALITY_GROUPS) == 3

    for signs in MODALITY_GROUPS.values():
        assert len(signs) == 4


def test_complete_zodiac_coverage():
    assert len(MODALITY_BY_SIGN) == 12
    assert dict(MODALITY_BY_SIGN) == EXPECTED_MODALITIES


def test_matrix_symmetry():
    assert len(MODALITY_MATRIX) == 3

    for i in range(3):
        assert len(MODALITY_MATRIX[i]) == 3

        for j in range(3):
            assert (
                MODALITY_MATRIX[i][j]
                == MODALITY_MATRIX[j][i]
            )


def test_matrix_diagonal():
    assert tuple(
        MODALITY_MATRIX[i][i]
        for i in range(3)
    ) == (70, 70, 80)


def test_score_distribution():
    scores = [
        calculate_modality_compatibility(
            first, second
        ).score
        for first, second in product(
            EXPECTED_MODALITIES, repeat=2
        )
    ]

    assert len(scores) == 144
    assert scores.count(70) == 32
    assert scores.count(75) == 32
    assert scores.count(80) == 16
    assert scores.count(85) == 32
    assert scores.count(90) == 32


def test_immutable_mapping():
    with pytest.raises(TypeError):
        MODALITY_BY_SIGN["Aries"] = "Mutable"


def test_explanation():
    result = calculate_modality_compatibility(
        "Aries", "Gemini"
    )

    assert "Cardinal" in result.explanation
    assert "Mutable" in result.explanation
    assert "90/100" in result.explanation


def test_research_disclaimer():
    result = calculate_modality_compatibility(
        "Aries", "Leo"
    )

    assert "not a scientifically" in (
        result.explanation.lower()
    )


def test_repeatability():
    first = calculate_modality_compatibility(
        "Aries", "Gemini"
    )

    second = calculate_modality_compatibility(
        "Aries", "Gemini"
    )

    assert first == second
