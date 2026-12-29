from dataclasses import dataclass
from math import isfinite
from types import MappingProxyType

from src.astrology.aspects import calculate_aspect


ASPECT_WEIGHTS = MappingProxyType({
    "Conjunction": 0.5,
    "Sextile": 0.7,
    "Square": -0.7,
    "Trine": 1.0,
    "Opposition": -0.5,
})


PLANET_WEIGHTS = MappingProxyType({
    "Sun": 1.0,
    "Moon": 1.0,
    "Mercury": 0.8,
    "Venus": 1.0,
    "Mars": 0.9,
    "Jupiter": 0.7,
    "Saturn": 0.7,
    "Uranus": 0.4,
    "Neptune": 0.4,
    "Pluto": 0.4,
})


@dataclass(frozen=True)
class SynastryContribution:
    first_planet: str
    second_planet: str
    aspect: str
    separation: float
    orb: float
    strength: float
    aspect_weight: float
    planet_weight: float
    contribution: float


@dataclass(frozen=True)
class SynastryResult:
    score: float
    maximum: int
    aspect_count: int
    positive_count: int
    negative_count: int
    contributions: tuple[SynastryContribution, ...]
    explanation: str


def get_planet_pair_weight(
    first_planet: str,
    second_planet: str,
) -> float:
    """Return a symmetric experimental planet weight."""

    if first_planet not in PLANET_WEIGHTS:
        raise ValueError("Unsupported first planet")

    if second_planet not in PLANET_WEIGHTS:
        raise ValueError("Unsupported second planet")

    return (
        PLANET_WEIGHTS[first_planet]
        + PLANET_WEIGHTS[second_planet]
    ) / 2


def validate_planetary_longitudes(
    positions: dict[str, float],
) -> None:
    """Validate planetary longitude inputs."""

    if not positions:
        raise ValueError("Planetary positions cannot be empty")

    for planet, longitude in positions.items():
        if planet not in PLANET_WEIGHTS:
            raise ValueError(
                f"Unsupported planet: {planet}"
            )

        if not isinstance(longitude, (int, float)):
            raise ValueError(
                "Longitude must be numeric"
            )

        if not isfinite(longitude):
            raise ValueError(
                "Longitude must be finite"
            )


def calculate_synastry(
    first_positions: dict[str, float],
    second_positions: dict[str, float],
) -> SynastryResult:
    """Calculate experimental planetary synastry."""

    validate_planetary_longitudes(first_positions)
    validate_planetary_longitudes(second_positions)

    contributions = []

    total_contribution = 0.0
    total_weight = 0.0

    for first_planet, first_longitude in sorted(
        first_positions.items()
    ):
        for second_planet, second_longitude in sorted(
            second_positions.items()
        ):
            planet_weight = get_planet_pair_weight(
                first_planet,
                second_planet,
            )

            total_weight += planet_weight

            aspect = calculate_aspect(
                first_planet,
                first_longitude,
                second_planet,
                second_longitude,
            )

            if aspect is None:
                continue

            aspect_weight = ASPECT_WEIGHTS[
                aspect.aspect
            ]

            strength = aspect.strength

            if not 0 <= strength <= 1:
                raise ValueError(
                    "Aspect strength must be between 0 and 1"
                )

            contribution = (
                aspect_weight
                * planet_weight
                * strength
            )

            total_contribution += contribution

            contributions.append(
                SynastryContribution(
                    first_planet=first_planet,
                    second_planet=second_planet,
                    aspect=aspect.aspect,
                    separation=aspect.separation,
                    orb=aspect.orb,
                    strength=strength,
                    aspect_weight=aspect_weight,
                    planet_weight=planet_weight,
                    contribution=contribution,
                )
            )

    normalized_score = 50 * (
        1 + total_contribution / total_weight
    )

    score = round(
        max(0.0, min(100.0, normalized_score)),
        4,
    )

    positive_count = sum(
        item.contribution > 0
        for item in contributions
    )

    negative_count = sum(
        item.contribution < 0
        for item in contributions
    )

    return SynastryResult(
        score=score,
        maximum=100,
        aspect_count=len(contributions),
        positive_count=positive_count,
        negative_count=negative_count,
        contributions=tuple(contributions),
        explanation=(
            f"Detected {len(contributions)} planetary aspects. "
            f"Positive weighted contributions: {positive_count}. "
            f"Negative weighted contributions: {negative_count}. "
            f"Experimental synastry score: {score}/100. "
            "This heuristic is not a scientifically "
            "validated prediction of relationship success."
        ),
    )
