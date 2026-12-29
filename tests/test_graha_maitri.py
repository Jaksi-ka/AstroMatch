from itertools import product

import pytest

from src.compatibility.vedic.graha_maitri import (
    SIGN_RULERS,
    PLANETARY_FRIENDS,
    PLANETARY_ENEMIES,
    FRIENDSHIP_SCORES,
    get_sign_ruler,
    get_planetary_relationship,
    calculate_graha_maitri,
)


EXPECTED_RULERS = {
    "Aries": "Mars",
    "Taurus": "Venus",
    "Gemini": "Mercury",
    "Cancer": "Moon",
    "Leo": "Sun",
    "Virgo": "Mercury",
    "Libra": "Venus",
    "Scorpio": "Mars",
    "Sagittarius": "Jupiter",
    "Capricorn": "Saturn",
    "Aquarius": "Saturn",
    "Pisces": "Jupiter",
}


PLANETS = (
    "Sun", "Moon", "Mars", "Mercury",
    "Jupiter", "Venus", "Saturn"
)


EXPECTED_RELATIONSHIPS = (
    ("Same", "Friend", "Friend", "Neutral",
     "Friend", "Enemy", "Enemy"),

    ("Friend", "Same", "Neutral", "Friend",
     "Neutral", "Neutral", "Neutral"),

    ("Friend", "Friend", "Same", "Enemy",
     "Friend", "Neutral", "Neutral"),

    ("Friend", "Enemy", "Neutral", "Same",
     "Neutral", "Friend", "Neutral"),

    ("Friend", "Friend", "Friend", "Enemy",
     "Same", "Enemy", "Neutral"),

    ("Enemy", "Enemy", "Neutral", "Friend",
     "Neutral", "Same", "Friend"),

    ("Enemy", "Enemy", "Enemy", "Friend",
     "Neutral", "Friend", "Same"),
)


EXPECTED_SCORES = (
    (5, 5, 5, 4, 5, 0, 0),
    (5, 5, 4, 1, 4, 0.5, 0.5),
    (5, 4, 5, 0.5, 5, 3, 0.5),
    (4, 1, 0.5, 5, 0.5, 5, 4),
    (5, 4, 5, 0.5, 5, 0.5, 3),
    (0, 0.5, 3, 5, 0.5, 5, 5),
    (0, 0.5, 0.5, 4, 3, 5, 5),
)


@pytest.mark.parametrize(
    "sign, ruler",
    list(EXPECTED_RULERS.items())
)
def test_sign_rulership(sign, ruler):
    assert get_sign_ruler(sign) == ruler


@pytest.mark.parametrize(
    "first, second",
    list(product(PLANETS, repeat=2))
)
def test_planetary_relationships(first, second):
    i = PLANETS.index(first)
    j = PLANETS.index(second)

    assert get_planetary_relationship(
        first, second
    ) == EXPECTED_RELATIONSHIPS[i][j]


@pytest.mark.parametrize(
    "first, second",
    list(product(EXPECTED_RULERS, repeat=2))
)
def test_all_moon_sign_combinations(first, second):
    first_ruler = EXPECTED_RULERS[first]
    second_ruler = EXPECTED_RULERS[second]

    i = PLANETS.index(first_ruler)
    j = PLANETS.index(second_ruler)

    result = calculate_graha_maitri(first, second)

    assert result.name == "Graha Maitri"
    assert result.maximum == 5
    assert result.score == EXPECTED_SCORES[i][j]
    assert 0 <= result.score <= 5

    reverse = calculate_graha_maitri(second, first)

    assert result.score == reverse.score


@pytest.mark.parametrize(
    "sign",
    ["aries", "ARIES", " Aries ", "aRiEs"]
)
def test_sign_normalization(sign):
    assert get_sign_ruler(sign) == "Mars"


@pytest.mark.parametrize(
    "invalid",
    ["", "Unknown", None, 123, []]
)
def test_invalid_sign(invalid):
    with pytest.raises(ValueError):
        get_sign_ruler(invalid)


@pytest.mark.parametrize(
    "invalid",
    ["", "Unknown", None, 123, []]
)
def test_invalid_planet(invalid):
    with pytest.raises(ValueError):
        get_planetary_relationship(invalid, "Sun")


def test_directional_relationship():
    assert get_planetary_relationship(
        "Moon", "Mercury"
    ) == "Friend"

    assert get_planetary_relationship(
        "Mercury", "Moon"
    ) == "Enemy"


def test_same_ruler():
    result = calculate_graha_maitri(
        "Aries", "Scorpio"
    )

    assert result.score == 5


def test_relationship_consistency():
    for planet in PLANETS:
        friends = PLANETARY_FRIENDS[planet]
        enemies = PLANETARY_ENEMIES[planet]

        assert friends.isdisjoint(enemies)
        assert planet not in friends
        assert planet not in enemies


def test_immutable_configuration():
    with pytest.raises(TypeError):
        SIGN_RULERS["Aries"] = "Sun"


def test_scoring_configuration():
    assert len(FRIENDSHIP_SCORES) == 9

    for score in FRIENDSHIP_SCORES.values():
        assert 0 <= score <= 5


def test_explanation():
    result = calculate_graha_maitri(
        "Cancer", "Gemini"
    )

    assert "Moon" in result.explanation
    assert "Mercury" in result.explanation
    assert "Friend" in result.explanation
    assert "Enemy" in result.explanation


def test_research_disclaimer():
    result = calculate_graha_maitri(
        "Aries", "Leo"
    )

    assert "Not a scientifically validated" in (
        result.explanation
    )
