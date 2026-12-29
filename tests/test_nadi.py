from itertools import product

import pytest

from src.astrology.nakshatra import NAKSHATRAS

from src.compatibility.vedic.nadi import (
    NADI_GROUPS,
    NADI_CATEGORIES,
    NADI_BY_NAKSHATRA,
    NADI_ALIASES,
    get_nadi,
    calculate_nadi,
)


EXPECTED_GROUPS = {
    "Adi": (
        "Ashwini", "Ardra", "Punarvasu",
        "Uttara Phalguni", "Hasta", "Jyeshtha",
        "Mula", "Shatabhisha", "Purva Bhadrapada",
    ),
    "Madhya": (
        "Bharani", "Mrigashira", "Pushya",
        "Purva Phalguni", "Chitra", "Anuradha",
        "Purva Ashadha", "Dhanishta",
        "Uttara Bhadrapada",
    ),
    "Antya": (
        "Krittika", "Rohini", "Ashlesha",
        "Magha", "Swati", "Vishakha",
        "Uttara Ashadha", "Shravana", "Revati",
    ),
}


EXPECTED_MAPPING = {
    nakshatra: nadi
    for nadi, names in EXPECTED_GROUPS.items()
    for nakshatra in names
}


def test_category_count():
    assert len(NADI_CATEGORIES) == 3


def test_nakshatra_count():
    assert len(NADI_BY_NAKSHATRA) == 27


def test_complete_coverage():
    assert set(NADI_BY_NAKSHATRA) == set(NAKSHATRAS)


def test_no_duplicate_nakshatras():
    names = [
        name
        for group in NADI_GROUPS.values()
        for name in group
    ]

    assert len(names) == len(set(names)) == 27


@pytest.mark.parametrize(
    "category", list(EXPECTED_GROUPS)
)
def test_group_size(category):
    assert len(NADI_GROUPS[category]) == 9


@pytest.mark.parametrize(
    "nakshatra, nadi",
    list(EXPECTED_MAPPING.items())
)
def test_nadi_classification(nakshatra, nadi):
    assert get_nadi(nakshatra) == nadi


@pytest.mark.parametrize(
    "first, second",
    list(product(EXPECTED_GROUPS, repeat=2))
)
def test_category_combinations(first, second):
    first_star = EXPECTED_GROUPS[first][0]
    second_star = EXPECTED_GROUPS[second][0]

    result = calculate_nadi(first_star, second_star)

    expected = 0 if first == second else 8

    assert result.score == expected


@pytest.mark.parametrize(
    "first, second",
    list(product(NAKSHATRAS, repeat=2))
)
def test_all_nakshatra_combinations(first, second):
    first_nadi = EXPECTED_MAPPING[first]
    second_nadi = EXPECTED_MAPPING[second]

    expected = 0 if first_nadi == second_nadi else 8

    result = calculate_nadi(first, second)
    reverse = calculate_nadi(second, first)

    assert result.name == "Nadi"
    assert result.maximum == 8
    assert result.score == expected
    assert result.score == reverse.score
    assert 0 <= result.score <= 8


@pytest.mark.parametrize(
    "nakshatra", NAKSHATRAS
)
def test_same_nakshatra(nakshatra):
    assert calculate_nadi(
        nakshatra, nakshatra
    ).score == 0


@pytest.mark.parametrize(
    "name",
    ["ashwini", "ASHWINI", " Ashwini ", "aShWiNi"]
)
def test_input_normalization(name):
    assert get_nadi(name) == "Adi"


@pytest.mark.parametrize(
    "invalid",
    ["", "Unknown", None, 123, []]
)
def test_invalid_nakshatra(invalid):
    with pytest.raises(ValueError):
        get_nadi(invalid)


def test_nadi_aliases():
    assert NADI_ALIASES == {
        "Adi": "Vata",
        "Madhya": "Pitta",
        "Antya": "Kapha",
    }


def test_score_distribution():
    scores = [
        calculate_nadi(first, second).score
        for first, second in product(
            NAKSHATRAS, repeat=2
        )
    ]

    assert len(scores) == 729
    assert scores.count(0) == 243
    assert scores.count(8) == 486


def test_immutable_mapping():
    with pytest.raises(TypeError):
        NADI_BY_NAKSHATRA["Ashwini"] = "Unknown"


def test_same_nadi_explanation():
    result = calculate_nadi("Ashwini", "Ardra")

    assert "Same Nadi" in result.explanation
    assert "Adi" in result.explanation


def test_different_nadi_explanation():
    result = calculate_nadi("Ashwini", "Bharani")

    assert "Different Nadi" in result.explanation
    assert "Adi" in result.explanation
    assert "Madhya" in result.explanation


def test_research_disclaimer():
    result = calculate_nadi("Ashwini", "Bharani")

    assert "Not a scientifically validated" in (
        result.explanation
    )

    assert "genetic compatibility" in result.explanation
