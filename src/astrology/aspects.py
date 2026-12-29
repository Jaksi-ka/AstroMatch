from dataclasses import dataclass
from math import isfinite
from itertools import combinations


ASPECT_DEFINITIONS = {
    "Conjunction": (0, 8),
    "Sextile": (60, 4),
    "Square": (90, 6),
    "Trine": (120, 6),
    "Opposition": (180, 8),
}


@dataclass(frozen=True)
class PlanetaryAspect:
    planet_one: str
    planet_two: str
    aspect: str
    separation: float
    exact_angle: float
    orb: float
    strength: float


def angular_separation(
    longitude_one: float,
    longitude_two: float
) -> float:
    """Calculate the shortest angular separation."""

    if not all(
        isfinite(value)
        for value in (longitude_one, longitude_two)
    ):
        raise ValueError("Longitudes must be finite")

    difference = abs(
        longitude_one % 360 - longitude_two % 360
    )

    return min(difference, 360 - difference)


def calculate_aspect(
    planet_one: str,
    longitude_one: float,
    planet_two: str,
    longitude_two: float
) -> PlanetaryAspect | None:
    """Identify a major planetary aspect."""

    separation = angular_separation(
        longitude_one, longitude_two
    )

    for name, (angle, max_orb) in ASPECT_DEFINITIONS.items():

        orb = abs(separation - angle)

        if orb <= max_orb:

            strength = max(0.0, 1 - orb / max_orb)

            return PlanetaryAspect(
                planet_one=planet_one,
                planet_two=planet_two,
                aspect=name,
                separation=separation,
                exact_angle=angle,
                orb=orb,
                strength=strength
            )

    return None


def calculate_chart_aspects(
    planetary_positions: dict[str, float]
) -> list[PlanetaryAspect]:
    """Calculate aspects within one birth chart."""

    aspects = []

    for first, second in combinations(
        planetary_positions.items(), 2
    ):
        result = calculate_aspect(
            first[0], first[1],
            second[0], second[1]
        )

        if result is not None:
            aspects.append(result)

    return aspects


def calculate_synastry_aspects(
    first_chart: dict[str, float],
    second_chart: dict[str, float]
) -> list[PlanetaryAspect]:
    """Calculate cross-chart aspects for two individuals."""

    aspects = []

    for first_name, first_longitude in first_chart.items():
        for second_name, second_longitude in second_chart.items():

            result = calculate_aspect(
                first_name,
                first_longitude,
                second_name,
                second_longitude
            )

            if result is not None:
                aspects.append(result)

    return aspects
