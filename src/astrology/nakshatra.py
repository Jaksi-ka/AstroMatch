from dataclasses import dataclass
from math import isfinite


NAKSHATRAS = (
    "Ashwini",
    "Bharani",
    "Krittika",
    "Rohini",
    "Mrigashira",
    "Ardra",
    "Punarvasu",
    "Pushya",
    "Ashlesha",
    "Magha",
    "Purva Phalguni",
    "Uttara Phalguni",
    "Hasta",
    "Chitra",
    "Swati",
    "Vishakha",
    "Anuradha",
    "Jyeshtha",
    "Mula",
    "Purva Ashadha",
    "Uttara Ashadha",
    "Shravana",
    "Dhanishta",
    "Shatabhisha",
    "Purva Bhadrapada",
    "Uttara Bhadrapada",
    "Revati",
)

PLANETARY_RULERS = (
    "Ketu",
    "Venus",
    "Sun",
    "Moon",
    "Mars",
    "Rahu",
    "Jupiter",
    "Saturn",
    "Mercury",
)

NAKSHATRA_WIDTH = 360 / 27
PADA_WIDTH = 360 / 108


@dataclass(frozen=True)
class NakshatraPosition:
    name: str
    index: int
    pada: int
    ruler: str
    longitude: float
    degree_in_nakshatra: float


def calculate_nakshatra(
    longitude: float
) -> NakshatraPosition:
    """Calculate Nakshatra from sidereal longitude."""

    if not isfinite(longitude):
        raise ValueError("Longitude must be finite")

    normalized = longitude % 360

    if normalized >= 360:
        normalized = 0.0

    pada_index = min(
        int(normalized * 108 / 360), 107
    )

    index = pada_index // 4
    pada = pada_index % 4 + 1

    degree = normalized - index * NAKSHATRA_WIDTH

    return NakshatraPosition(
        name=NAKSHATRAS[index],
        index=index,
        pada=pada,
        ruler=PLANETARY_RULERS[index % 9],
        longitude=normalized,
        degree_in_nakshatra=degree
    )
