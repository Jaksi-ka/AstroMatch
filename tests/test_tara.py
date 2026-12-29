from itertools import product

import pytest

from src.astrology.nakshatra import NAKSHATRAS

from src.compatibility.vedic.tara import (
    TARA_CLASSIFICATIONS,
    FAVORABLE_REMAINDERS,
    get_nakshatra_index,
    calculate_tara_distance,
    calculate_directional_tara,
    calculate_tara,
)


NAKSHATRA_PAIRS = list(product(NAKSHATRAS, repeat=2))


def test_nakshatra_count():
    assert len(NAKSHATRAS) == 27


def test_tara_classification_count():
    assert len(TARA_CLASSIFICATIONS) == 9


@pytest.mark.parametrize(
    "index, name",
    list(enumerate(NAKSHATRAS))
)
def test_nakshatra_index(index, name):
    assert get_nakshatra_index(name) == index


@pytest.mark.parametrize(
    "first, second, expected",
    [
        ("Ashwini", "Ashwini", 1),
        ("Ashwini", "Bharani", 2),
        ("Bharani", "Ashwini", 27),
        ("Ashwini", "Revati", 27),
        ("Revati", "Ashwini", 2),
        ("Ashwini", "Krittika", 3),
    ]
)
def test_circular_distance(first, second, expected):
    assert calculate_tara_distance(
        first, second
    ) == expected


@pytest.mark.parametrize(
    "index, classification, expected",
    [
        (0, "Janma", 0),
        (1, "Sampat", 1.5),
        (2, "Vipat", 0),
        (3, "Kshema", 1.5),
        (4, "Pratyari", 0),
        (5, "Sadhaka", 1.5),
        (6, "Naidhana", 0),
        (7, "Mitra", 1.5),
        (8, "Parama Mitra", 1.5),
    ]
)
def test_directional_scoring(
    index, classification, expected
):
    name, score = calculate_directional_tara(
        "Ashwini",
        NAKSHATRAS[index]
    )

    assert name == classification
    assert score == expected


@pytest.mark.parametrize(
    "first, second",
    NAKSHATRA_PAIRS
)
def test_all_nakshatra_combinations(first, second):
    first_index = NAKSHATRAS.index(first)
    second_index = NAKSHATRAS.index(second)

    forward = (second_index - first_index) % 27 + 1
    reverse = (first_index - second_index) % 27 + 1

    favorable = {0, 2, 4, 6, 8}

    expected = (
        (1.5 if forward % 9 in favorable else 0)
        + (1.5 if reverse % 9 in favorable else 0)
    )

    result = calculate_tara(first, second)

    assert result.name == "Tara"
    assert result.maximum == 3
    assert result.score == expected
    assert result.score in {0, 1.5, 3}

    assert result.score == calculate_tara(
        second, first
    ).score


@pytest.mark.parametrize(
    "name",
    ["ashwini", "ASHWINI", " Ashwini ", "aShWiNi"]
)
def test_input_normalization(name):
    assert get_nakshatra_index(name) == 0


@pytest.mark.parametrize(
    "invalid",
    ["", "Unknown", None, 123, []]
)
def test_invalid_nakshatra(invalid):
    with pytest.raises(ValueError):
        get_nakshatra_index(invalid)


@pytest.mark.parametrize("name", NAKSHATRAS)
def test_same_nakshatra(name):
    assert calculate_tara(name, name).score == 0


def test_favorable_remainders():
    assert FAVORABLE_REMAINDERS == {0, 2, 4, 6, 8}


def test_immutable_classifications():
    with pytest.raises(TypeError):
        TARA_CLASSIFICATIONS[1] = "Unknown"


def test_explanation():
    result = calculate_tara("Ashwini", "Bharani")

    assert "Sampat" in result.explanation
    assert "Parama Mitra" in result.explanation


def test_research_disclaimer():
    result = calculate_tara("Ashwini", "Bharani")

    assert "Not a scientifically validated" in (
        result.explanation
    )


def test_score_distribution():
    scores = [
        calculate_tara(first, second).score
        for first, second in NAKSHATRA_PAIRS
    ]

    assert scores.count(0) == 81
    assert scores.count(1.5) == 486
    assert scores.count(3) == 162
    assert len(scores) == 729
