from dataclasses import dataclass
from math import isfinite


ZODIAC_SIGNS = (
    "Aries",
    "Taurus",
    "Gemini",
    "Cancer",
    "Leo",
    "Virgo",
    "Libra",
    "Scorpio",
    "Sagittarius",
    "Capricorn",
    "Aquarius",
    "Pisces",
)

ELEMENTS = (
    "Fire", "Earth", "Air", "Water"
)

MODALITIES = (
    "Cardinal", "Fixed", "Mutable"
)


@dataclass(frozen=True)
class ZodiacPosition:
    sign: str
    sign_index: int
    longitude: float
    degree_in_sign: float
    element: str
    modality: str


def get_zodiac_position(longitude: float) -> ZodiacPosition:
    """Convert ecliptic longitude into a zodiac position."""

    if not isfinite(longitude):
        raise ValueError("Longitude must be finite")

    normalized = longitude % 360
    index = int(normalized // 30)

    return ZodiacPosition(
        sign=ZODIAC_SIGNS[index],
        sign_index=index,
        longitude=normalized,
        degree_in_sign=normalized % 30,
        element=ELEMENTS[index % 4],
        modality=MODALITIES[index % 3]
    )


def get_zodiac_sign(longitude: float) -> str:
    return get_zodiac_position(longitude).sign
