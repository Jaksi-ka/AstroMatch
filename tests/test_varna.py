from itertools import product

import pytest

from src.compatibility.vedic.varna import (
    VARNA_BY_SIGN,
    VARNA_RANKS,
    get_varna,
    calculate_varna,
)


EXPECTED_GROUPS = {
    "Brahmin": ("Cancer", "Scorpio", "Pisces"),
    "Kshatriya": ("Aries", "Leo", "Sagittarius"),
    "Vaishya": ("Taurus", "Virgo", "Capricorn"),
    "Shudra": ("Gemini", "Libra", "Aquarius"),
}

EXPECTED_RANKS = {
    "Brahmin": 4,
    "Kshatriya": 3,
    "Vaishya": 2,
    "Shudra": 1,
}

EXPECTED_SIGNS = {
    sign: category
    for category, signs in EXPECTED_GROUPS.items()
    for sign in signs
}

SIGN_PAIRS = list(product(EXPECTED_SIGNS, repeat=2))


def test_total_moon_signs():
    assert len(VARNA_BY_SIGN) == 12


def test_total_varna_categories():
    assert len(VARNA_RANKS) == 4


@pytest.mark.parametrize(
    "sign, expected",
    list(EXPECTED_SIGNS.items())
)
def test_varna_mapping(sign, expected):
    assert get_varna(sign) == expected


@pytest.mark.parametrize("groom, bride", SIGN_PAIRS)
def test_all_moon_sign_combinations(groom, bride):
    groom_rank = EXPECTED_RANKS[EXPECTED_SIGNS[groom]]
    bride_rank = EXPECTED_RANKS[EXPECTED_SIGNS[bride]]

    expected = 1.0 if groom_rank >= bride_rank else 0.0

    result = calculate_varna(groom, bride)

    assert result.name == "Varna"
    assert result.maximum == 1
    assert result.score == expected


@pytest.mark.parametrize(
    "sign",
    ["aries", "ARIES", " Aries ", "aRiEs"]
)
def test_input_normalization(sign):
    assert get_varna(sign) == "Kshatriya"


@pytest.mark.parametrize(
    "invalid",
    ["", "Unknown", "Sun", None, 123, []]
)
def test_invalid_moon_sign(invalid):
    with pytest.raises(ValueError):
        get_varna(invalid)


def test_directional_scoring():
    forward = calculate_varna("Cancer", "Gemini")
    reverse = calculate_varna("Gemini", "Cancer")

    assert forward.score == 1
    assert reverse.score == 0


def test_equal_classification():
    result = calculate_varna("Cancer", "Scorpio")
    assert result.score == 1


def test_explanation():
    result = calculate_varna("Leo", "Taurus")

    assert "Kshatriya" in result.explanation
    assert "Vaishya" in result.explanation


def test_ethical_disclaimer():
    result = calculate_varna("Leo", "Taurus")

    assert "human worth" in result.explanation
    assert "relationship success" in result.explanation


def test_immutable_sign_mapping():
    with pytest.raises(TypeError):
        VARNA_BY_SIGN["Aries"] = "Unknown"


def test_immutable_rank_mapping():
    with pytest.raises(TypeError):
        VARNA_RANKS["Brahmin"] = 10


def test_score_distribution():
    scores = [
        calculate_varna(groom, bride).score
        for groom, bride in SIGN_PAIRS
    ]

    assert scores.count(1.0) == 90
    assert scores.count(0.0) == 54
    assert len(scores) == 144
