from itertools import product

import pytest

from src.astrology.zodiac import ZODIAC_SIGNS

from src.compatibility.vedic.bhakoot import (
    UNFAVORABLE_RELATIONSHIPS,
    get_sign_index,
    calculate_sign_distance,
    get_bhakoot_relationship,
    calculate_bhakoot,
)


EXPECTED_SIGNS = (
    "Aries", "Taurus", "Gemini",
    "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius",
    "Capricorn", "Aquarius", "Pisces",
)


EXPECTED_RELATIONSHIPS = (
    (1, 1),
    (2, 12),
    (3, 11),
    (4, 10),
    (5, 9),
    (6, 8),
    (7, 7),
    (6, 8),
    (5, 9),
    (4, 10),
    (3, 11),
    (2, 12),
)


EXPECTED_SCORES = (
    7, 0, 7, 7, 0, 0,
    7, 0, 0, 7, 7, 0,
)


@pytest.mark.parametrize(
    "index, sign",
    list(enumerate(EXPECTED_SIGNS))
)
def test_sign_index(index, sign):
    assert get_sign_index(sign) == index


@pytest.mark.parametrize(
    "first, second",
    list(product(EXPECTED_SIGNS, repeat=2))
)
def test_all_sign_combinations(first, second):
    i = EXPECTED_SIGNS.index(first)
    j = EXPECTED_SIGNS.index(second)

    offset = (j - i) % 12

    relationship = get_bhakoot_relationship(
        first, second
    )

    result = calculate_bhakoot(first, second)

    assert relationship == EXPECTED_RELATIONSHIPS[offset]
    assert result.name == "Bhakoot"
    assert result.maximum == 7
    assert result.score == EXPECTED_SCORES[offset]

    reverse = calculate_bhakoot(second, first)

    assert result.score == reverse.score


@pytest.mark.parametrize(
    "sign", EXPECTED_SIGNS
)
def test_same_sign(sign):
    assert calculate_sign_distance(sign, sign) == 1
    assert get_bhakoot_relationship(sign, sign) == (1, 1)
    assert calculate_bhakoot(sign, sign).score == 7


@pytest.mark.parametrize(
    "first, second, expected",
    [
        ("Aries", "Taurus", 2),
        ("Taurus", "Aries", 12),
        ("Pisces", "Aries", 2),
        ("Aries", "Pisces", 12),
        ("Aries", "Libra", 7),
        ("Libra", "Aries", 7),
    ]
)
def test_cyclic_distance(first, second, expected):
    assert calculate_sign_distance(
        first, second
    ) == expected


@pytest.mark.parametrize(
    "sign",
    ["aries", "ARIES", " Aries ", "aRiEs"]
)
def test_input_normalization(sign):
    assert get_sign_index(sign) == 0


@pytest.mark.parametrize(
    "invalid",
    ["", "Unknown", None, 123, []]
)
def test_invalid_sign(invalid):
    with pytest.raises(ValueError):
        get_sign_index(invalid)


def test_zodiac_order():
    assert tuple(ZODIAC_SIGNS) == EXPECTED_SIGNS


def test_unfavorable_relationships():
    assert UNFAVORABLE_RELATIONSHIPS == {
        (2, 12),
        (5, 9),
        (6, 8),
    }


def test_score_distribution():
    scores = [
        calculate_bhakoot(first, second).score
        for first, second in product(
            EXPECTED_SIGNS, repeat=2
        )
    ]

    assert len(scores) == 144
    assert scores.count(0) == 72
    assert scores.count(7) == 72


def test_relationship_distribution():
    relationships = [
        get_bhakoot_relationship(first, second)
        for first, second in product(
            EXPECTED_SIGNS, repeat=2
        )
    ]

    assert relationships.count((1, 1)) == 12
    assert relationships.count((7, 7)) == 12

    for relationship in [
        (2, 12), (3, 11), (4, 10),
        (5, 9), (6, 8)
    ]:
        assert relationships.count(relationship) == 24


def test_explanation():
    result = calculate_bhakoot("Aries", "Leo")

    assert "Aries" in result.explanation
    assert "Leo" in result.explanation
    assert "5-9" in result.explanation


def test_research_disclaimer():
    result = calculate_bhakoot("Aries", "Leo")

    assert "Not a scientifically validated" in (
        result.explanation
    )
