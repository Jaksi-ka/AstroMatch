from itertools import product

import pytest

from src.astrology.nakshatra import NAKSHATRAS

from src.compatibility.vedic.gana import (
    GANA_GROUPS,
    GANA_CATEGORIES,
    GANA_BY_NAKSHATRA,
    GANA_MATRIX,
    get_gana,
    calculate_gana,
)


EXPECTED_GROUPS = {
    "Deva": (
        "Ashwini", "Mrigashira", "Punarvasu",
        "Pushya", "Hasta", "Swati",
        "Anuradha", "Shravana", "Revati",
    ),
    "Manushya": (
        "Bharani", "Rohini", "Ardra",
        "Purva Phalguni", "Uttara Phalguni",
        "Purva Ashadha", "Uttara Ashadha",
        "Purva Bhadrapada", "Uttara Bhadrapada",
    ),
    "Rakshasa": (
        "Krittika", "Ashlesha", "Magha",
        "Chitra", "Vishakha", "Jyeshtha",
        "Mula", "Dhanishta", "Shatabhisha",
    ),
}


EXPECTED_MAPPING = {
    nakshatra: gana
    for gana, names in EXPECTED_GROUPS.items()
    for nakshatra in names
}


EXPECTED_MATRIX = (
    (6, 6, 0),
    (5, 6, 0),
    (1, 0, 6),
)


def test_category_count():
    assert len(GANA_CATEGORIES) == 3


def test_nakshatra_count():
    assert len(GANA_BY_NAKSHATRA) == 27


def test_complete_coverage():
    assert set(GANA_BY_NAKSHATRA) == set(NAKSHATRAS)


def test_no_duplicate_nakshatras():
    names = [
        name
        for group in GANA_GROUPS.values()
        for name in group
    ]

    assert len(names) == len(set(names)) == 27


@pytest.mark.parametrize(
    "category", list(EXPECTED_GROUPS)
)
def test_group_size(category):
    assert len(GANA_GROUPS[category]) == 9


@pytest.mark.parametrize(
    "nakshatra, gana",
    list(EXPECTED_MAPPING.items())
)
def test_gana_classification(nakshatra, gana):
    assert get_gana(nakshatra) == gana


@pytest.mark.parametrize(
    "first, second",
    list(product(EXPECTED_GROUPS, repeat=2))
)
def test_all_category_combinations(first, second):
    first_star = EXPECTED_GROUPS[first][0]
    second_star = EXPECTED_GROUPS[second][0]

    i = list(EXPECTED_GROUPS).index(first)
    j = list(EXPECTED_GROUPS).index(second)

    result = calculate_gana(first_star, second_star)

    assert result.score == EXPECTED_MATRIX[i][j]


@pytest.mark.parametrize(
    "first, second",
    list(product(NAKSHATRAS, repeat=2))
)
def test_all_nakshatra_combinations(first, second):
    first_gana = EXPECTED_MAPPING[first]
    second_gana = EXPECTED_MAPPING[second]

    i = list(EXPECTED_GROUPS).index(first_gana)
    j = list(EXPECTED_GROUPS).index(second_gana)

    result = calculate_gana(first, second)

    assert result.name == "Gana"
    assert result.maximum == 6
    assert result.score == EXPECTED_MATRIX[i][j]
    assert 0 <= result.score <= 6


@pytest.mark.parametrize(
    "name",
    ["ashwini", "ASHWINI", " Ashwini ", "aShWiNi"]
)
def test_input_normalization(name):
    assert get_gana(name) == "Deva"


@pytest.mark.parametrize(
    "invalid",
    ["", "Unknown", None, 123, []]
)
def test_invalid_nakshatra(invalid):
    with pytest.raises(ValueError):
        get_gana(invalid)


def test_directional_scoring():
    forward = calculate_gana("Ashwini", "Rohini")
    reverse = calculate_gana("Rohini", "Ashwini")

    assert forward.score == 6
    assert reverse.score == 5
    assert forward.score != reverse.score


def test_matrix_configuration():
    assert GANA_MATRIX == EXPECTED_MATRIX

    for row in GANA_MATRIX:
        assert len(row) == 3
        assert all(0 <= score <= 6 for score in row)


def test_score_distribution():
    scores = [
        calculate_gana(first, second).score
        for first, second in product(NAKSHATRAS, repeat=2)
    ]

    assert len(scores) == 729
    assert scores.count(0) == 243
    assert scores.count(1) == 81
    assert scores.count(5) == 81
    assert scores.count(6) == 324


def test_immutable_mapping():
    with pytest.raises(TypeError):
        GANA_BY_NAKSHATRA["Ashwini"] = "Unknown"


def test_explanation():
    result = calculate_gana("Ashwini", "Rohini")

    assert "Deva" in result.explanation
    assert "Manushya" in result.explanation
    assert "6/6" in result.explanation


def test_research_disclaimer():
    result = calculate_gana("Ashwini", "Rohini")

    assert "scientifically validated" in result.explanation
