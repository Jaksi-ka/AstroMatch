from types import MappingProxyType

from src.compatibility.vedic.ashtakoota import KootaScore


SIGN_RULERS = MappingProxyType({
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
})


PLANETARY_FRIENDS = MappingProxyType({
    "Sun": frozenset({"Moon", "Mars", "Jupiter"}),
    "Moon": frozenset({"Sun", "Mercury"}),
    "Mars": frozenset({"Sun", "Moon", "Jupiter"}),
    "Mercury": frozenset({"Sun", "Venus"}),
    "Jupiter": frozenset({"Sun", "Moon", "Mars"}),
    "Venus": frozenset({"Mercury", "Saturn"}),
    "Saturn": frozenset({"Mercury", "Venus"}),
})


PLANETARY_ENEMIES = MappingProxyType({
    "Sun": frozenset({"Venus", "Saturn"}),
    "Moon": frozenset(),
    "Mars": frozenset({"Mercury"}),
    "Mercury": frozenset({"Moon"}),
    "Jupiter": frozenset({"Mercury", "Venus"}),
    "Venus": frozenset({"Sun", "Moon"}),
    "Saturn": frozenset({"Sun", "Moon", "Mars"}),
})


# Selected provisional traditional scoring convention.
FRIENDSHIP_SCORES = MappingProxyType({
    ("Friend", "Friend"): 5.0,
    ("Friend", "Neutral"): 4.0,
    ("Neutral", "Friend"): 4.0,
    ("Neutral", "Neutral"): 3.0,
    ("Friend", "Enemy"): 1.0,
    ("Enemy", "Friend"): 1.0,
    ("Neutral", "Enemy"): 0.5,
    ("Enemy", "Neutral"): 0.5,
    ("Enemy", "Enemy"): 0.0,
})


def get_sign_ruler(moon_sign: str) -> str:
    """Return the traditional ruler of a Moon sign."""

    if not isinstance(moon_sign, str):
        raise ValueError("Moon sign must be a string")

    normalized = moon_sign.strip().title()

    if normalized not in SIGN_RULERS:
        raise ValueError("Invalid Moon sign")

    return SIGN_RULERS[normalized]


def get_planetary_relationship(
    first_planet: str,
    second_planet: str
) -> str:
    """Return a directional planetary relationship."""

    if not all(
        isinstance(planet, str)
        for planet in (first_planet, second_planet)
    ):
        raise ValueError("Planet names must be strings")

    first = first_planet.strip().title()
    second = second_planet.strip().title()

    if (
        first not in PLANETARY_FRIENDS
        or second not in PLANETARY_FRIENDS
    ):
        raise ValueError("Invalid planetary ruler")

    if first == second:
        return "Same"

    if second in PLANETARY_FRIENDS[first]:
        return "Friend"

    if second in PLANETARY_ENEMIES[first]:
        return "Enemy"

    return "Neutral"


def calculate_graha_maitri(
    first_moon_sign: str,
    second_moon_sign: str
) -> KootaScore:
    """Calculate bidirectional planetary friendship."""

    first_ruler = get_sign_ruler(first_moon_sign)
    second_ruler = get_sign_ruler(second_moon_sign)

    forward = get_planetary_relationship(
        first_ruler, second_ruler
    )

    reverse = get_planetary_relationship(
        second_ruler, first_ruler
    )

    if first_ruler == second_ruler:
        score = 5.0
    else:
        score = FRIENDSHIP_SCORES[(forward, reverse)]

    return KootaScore(
        name="Graha Maitri",
        score=score,
        explanation=(
            f"Moon sign rulers: "
            f"{first_ruler} and {second_ruler}. "
            f"Forward relationship: {forward}. "
            f"Reverse relationship: {reverse}. "
            f"Traditional Graha Maitri score: {score}/5. "
            "Not a scientifically validated measure "
            "of psychological compatibility."
        )
    )
