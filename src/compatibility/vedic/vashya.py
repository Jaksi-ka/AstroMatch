from math import isfinite
from types import MappingProxyType

from src.astrology.zodiac import get_zodiac_position
from src.compatibility.vedic.ashtakoota import KootaScore


VASHYA_BY_SIGN = MappingProxyType({
    "Aries": "Chatushpada",
    "Taurus": "Chatushpada",
    "Gemini": "Manava",
    "Cancer": "Jalachara",
    "Leo": "Vanachara",
    "Virgo": "Manava",
    "Libra": "Manava",
    "Scorpio": "Keeta",
    "Aquarius": "Manava",
    "Pisces": "Jalachara",
})


VASHYA_CATEGORIES = (
    "Chatushpada",
    "Manava",
    "Jalachara",
    "Vanachara",
    "Keeta",
)


# Provisional scoring convention.
# Requires independent traditional source verification.
VASHYA_MATRIX = (
    (2.0, 1.0, 1.0, 0.5, 1.0),
    (1.0, 2.0, 0.5, 0.0, 1.0),
    (1.0, 0.5, 2.0, 1.0, 1.0),
    (0.5, 0.0, 1.0, 2.0, 0.0),
    (1.0, 1.0, 1.0, 0.0, 2.0),
)


def get_vashya(moon_longitude: float) -> str:
    """Determine Vashya from sidereal Moon longitude."""

    if not isfinite(moon_longitude):
        raise ValueError("Moon longitude must be finite")

    position = get_zodiac_position(moon_longitude)

    if position.sign == "Sagittarius":
        if position.degree_in_sign < 15:
            return "Manava"
        return "Chatushpada"

    if position.sign == "Capricorn":
        if position.degree_in_sign < 15:
            return "Chatushpada"
        return "Jalachara"

    return VASHYA_BY_SIGN[position.sign]


def calculate_vashya(
    first_moon_longitude: float,
    second_moon_longitude: float
) -> KootaScore:
    """Calculate Vashya using a provisional scoring matrix."""

    first_category = get_vashya(first_moon_longitude)
    second_category = get_vashya(second_moon_longitude)

    first_index = VASHYA_CATEGORIES.index(first_category)
    second_index = VASHYA_CATEGORIES.index(second_category)

    score = VASHYA_MATRIX[first_index][second_index]

    return KootaScore(
        name="Vashya",
        score=score,
        explanation=(
            f"Traditional categories: "
            f"{first_category} and {second_category}. "
            f"Provisional Vashya score: {score}/2. "
            "Not a scientifically validated measure "
            "of relationship attraction."
        )
    )
