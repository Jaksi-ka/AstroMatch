from dataclasses import dataclass
from types import MappingProxyType

from src.astrology.zodiac import get_zodiac_position


MODALITY_GROUPS = MappingProxyType({
    "Cardinal": (
        "Aries",
        "Cancer",
        "Libra",
        "Capricorn",
    ),
    "Fixed": (
        "Taurus",
        "Leo",
        "Scorpio",
        "Aquarius",
    ),
    "Mutable": (
        "Gemini",
        "Virgo",
        "Sagittarius",
        "Pisces",
    ),
})


MODALITY_BY_SIGN = MappingProxyType({
    sign: modality
    for modality, signs in MODALITY_GROUPS.items()
    for sign in signs
})


MODALITY_CATEGORIES = (
    "Cardinal",
    "Fixed",
    "Mutable",
)


MODALITY_MATRIX = (
    (70, 75, 90),
    (75, 70, 85),
    (90, 85, 80),
)


@dataclass(frozen=True)
class ModalityCompatibility:
    first_sign: str
    second_sign: str
    first_modality: str
    second_modality: str
    score: float
    maximum: int
    classification: str
    explanation: str


def get_modality(zodiac_sign: str) -> str:
    """Return the traditional zodiac modality."""

    if not isinstance(zodiac_sign, str):
        raise ValueError("Zodiac sign must be a string")

    normalized = zodiac_sign.strip().title()

    if normalized not in MODALITY_BY_SIGN:
        raise ValueError("Invalid zodiac sign")

    return MODALITY_BY_SIGN[normalized]


def classify_modality_score(score: float) -> str:
    """Classify experimental modality alignment."""

    if not 0 <= score <= 100:
        raise ValueError("Score must be between 0 and 100")

    if score >= 85:
        return "High symbolic alignment"

    if score >= 70:
        return "Moderate symbolic alignment"

    return "Low symbolic alignment"


def calculate_modality_compatibility(
    first_sign: str,
    second_sign: str,
) -> ModalityCompatibility:
    """Calculate experimental modality compatibility."""

    first_modality = get_modality(first_sign)
    second_modality = get_modality(second_sign)

    first_index = MODALITY_CATEGORIES.index(
        first_modality
    )

    second_index = MODALITY_CATEGORIES.index(
        second_modality
    )

    score = MODALITY_MATRIX[first_index][second_index]

    classification = classify_modality_score(score)

    return ModalityCompatibility(
        first_sign=first_sign.strip().title(),
        second_sign=second_sign.strip().title(),
        first_modality=first_modality,
        second_modality=second_modality,
        score=float(score),
        maximum=100,
        classification=classification,
        explanation=(
            f"Traditional modalities: "
            f"{first_modality} and {second_modality}. "
            f"Experimental alignment score: {score}/100. "
            f"Classification: {classification}. "
            "This heuristic is not a scientifically "
            "validated prediction of relationship success."
        ),
    )


def calculate_modality_compatibility_from_longitudes(
    first_longitude: float,
    second_longitude: float,
) -> ModalityCompatibility:
    """Calculate modality alignment from tropical longitudes."""

    first = get_zodiac_position(first_longitude)
    second = get_zodiac_position(second_longitude)

    return calculate_modality_compatibility(
        first.sign,
        second.sign,
    )
