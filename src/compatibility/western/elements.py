from dataclasses import dataclass
from types import MappingProxyType

from src.astrology.zodiac import get_zodiac_position


ELEMENT_GROUPS = MappingProxyType({
    "Fire": (
        "Aries", "Leo", "Sagittarius",
    ),
    "Earth": (
        "Taurus", "Virgo", "Capricorn",
    ),
    "Air": (
        "Gemini", "Libra", "Aquarius",
    ),
    "Water": (
        "Cancer", "Scorpio", "Pisces",
    ),
})


ELEMENT_BY_SIGN = MappingProxyType({
    sign: element
    for element, signs in ELEMENT_GROUPS.items()
    for sign in signs
})


ELEMENT_CATEGORIES = (
    "Fire",
    "Earth",
    "Air",
    "Water",
)


ELEMENT_MATRIX = (
    (100, 50, 90, 40),
    (50, 100, 40, 90),
    (90, 40, 100, 50),
    (40, 90, 50, 100),
)


@dataclass(frozen=True)
class ElementCompatibility:
    first_sign: str
    second_sign: str
    first_element: str
    second_element: str
    score: float
    maximum: int
    classification: str
    explanation: str


def get_element(zodiac_sign: str) -> str:
    """Return the traditional zodiac element."""

    if not isinstance(zodiac_sign, str):
        raise ValueError("Zodiac sign must be a string")

    normalized = zodiac_sign.strip().title()

    if normalized not in ELEMENT_BY_SIGN:
        raise ValueError("Invalid zodiac sign")

    return ELEMENT_BY_SIGN[normalized]


def classify_element_score(score: float) -> str:
    """Classify experimental symbolic alignment."""

    if not 0 <= score <= 100:
        raise ValueError("Score must be between 0 and 100")

    if score >= 90:
        return "High symbolic alignment"

    if score >= 50:
        return "Moderate symbolic alignment"

    return "Low symbolic alignment"


def calculate_element_compatibility(
    first_sign: str,
    second_sign: str,
) -> ElementCompatibility:
    """Calculate experimental element compatibility."""

    first_element = get_element(first_sign)
    second_element = get_element(second_sign)

    first_index = ELEMENT_CATEGORIES.index(
        first_element
    )

    second_index = ELEMENT_CATEGORIES.index(
        second_element
    )

    score = ELEMENT_MATRIX[first_index][second_index]

    classification = classify_element_score(score)

    return ElementCompatibility(
        first_sign=first_sign.strip().title(),
        second_sign=second_sign.strip().title(),
        first_element=first_element,
        second_element=second_element,
        score=float(score),
        maximum=100,
        classification=classification,
        explanation=(
            f"Traditional elements: "
            f"{first_element} and {second_element}. "
            f"Experimental alignment score: {score}/100. "
            f"Classification: {classification}. "
            "This heuristic is not a scientifically "
            "validated prediction of relationship success."
        ),
    )


def calculate_element_compatibility_from_longitudes(
    first_longitude: float,
    second_longitude: float,
) -> ElementCompatibility:
    """Calculate compatibility from tropical longitudes."""

    first = get_zodiac_position(first_longitude)
    second = get_zodiac_position(second_longitude)

    return calculate_element_compatibility(
        first.sign,
        second.sign,
    )
