from dataclasses import dataclass
from math import isfinite

import swisseph as swe

from src.astrology.planetary_positions import EPHEMERIS_LOCK
from src.astrology.zodiac import get_zodiac_position


@dataclass(frozen=True)
class AscendantPosition:
    longitude: float
    sign: str
    degree_in_sign: float
    element: str
    modality: str
    zodiac: str


def calculate_ascendant(
    julian_day: float,
    latitude: float,
    longitude: float,
    zodiac: str = "sidereal"
) -> AscendantPosition:
    """Calculate the Ascendant for a birth location and time."""

    if not isfinite(julian_day):
        raise ValueError("Invalid Julian Day")

    if not isfinite(latitude) or not -90 < latitude < 90:
        raise ValueError("Invalid latitude")

    if not isfinite(longitude) or not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude")

    if zodiac not in {"sidereal", "tropical"}:
        raise ValueError("Unsupported zodiac system")

    flags = 0

    with EPHEMERIS_LOCK:
        if zodiac == "sidereal":
            swe.set_sid_mode(swe.SIDM_LAHIRI)
            flags |= swe.FLG_SIDEREAL

        _, ascmc = swe.houses_ex(
            julian_day,
            latitude,
            longitude,
            b'E',
            flags
        )

    ascendant_longitude = ascmc[0] % 360

    position = get_zodiac_position(ascendant_longitude)

    return AscendantPosition(
        longitude=ascendant_longitude,
        sign=position.sign,
        degree_in_sign=position.degree_in_sign,
        element=position.element,
        modality=position.modality,
        zodiac=zodiac
    )
