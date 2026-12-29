from dataclasses import dataclass
from math import isfinite

from src.astrology.zodiac import get_zodiac_sign


@dataclass(frozen=True)
class HousePosition:
    number: int
    longitude: float
    sign: str


def calculate_houses(
    ascendant: float,
    system: str = "whole_sign"
) -> dict[int, HousePosition]:
    """Calculate twelve astrological house cusps."""

    if not isfinite(ascendant):
        raise ValueError("Invalid Ascendant longitude")

    if system not in {"whole_sign", "equal"}:
        raise ValueError("Unsupported house system")

    normalized = ascendant % 360

    if normalized >= 360:
        normalized = 0.0

    if system == "whole_sign":
        start = int(normalized // 30) * 30
    else:
        start = normalized

    houses = {}

    for index in range(12):
        longitude = (start + index * 30) % 360

        houses[index + 1] = HousePosition(
            number=index + 1,
            longitude=longitude,
            sign=get_zodiac_sign(longitude)
        )

    return houses


def get_planet_house(
    planet_longitude: float,
    ascendant: float,
    system: str = "whole_sign"
) -> int:
    """Determine the house occupied by a planet."""

    if not isfinite(planet_longitude):
        raise ValueError("Invalid planetary longitude")

    houses = calculate_houses(ascendant, system)

    start = houses[1].longitude

    relative = (planet_longitude % 360 - start) % 360

    return min(int(relative // 30) + 1, 12)


def assign_planets_to_houses(
    planetary_positions: dict[str, float],
    ascendant: float,
    system: str = "whole_sign"
) -> dict[str, int]:
    """Assign multiple planets to their respective houses."""

    calculate_houses(ascendant, system)

    return {
        planet: get_planet_house(
            longitude, ascendant, system
        )
        for planet, longitude in planetary_positions.items()
    }
