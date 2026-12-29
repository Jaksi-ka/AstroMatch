from src.astrology.zodiac import ZODIAC_SIGNS
from src.compatibility.vedic.ashtakoota import KootaScore


# Provisional traditional scoring convention.
UNFAVORABLE_RELATIONSHIPS = frozenset({
    (2, 12),
    (5, 9),
    (6, 8),
})


def get_sign_index(moon_sign: str) -> int:
    """Return the zero-based zodiac sign index."""

    if not isinstance(moon_sign, str):
        raise ValueError("Moon sign must be a string")

    normalized = moon_sign.strip().title()

    if normalized not in ZODIAC_SIGNS:
        raise ValueError("Invalid Moon sign")

    return ZODIAC_SIGNS.index(normalized)


def calculate_sign_distance(
    first_moon_sign: str,
    second_moon_sign: str
) -> int:
    """Calculate inclusive forward zodiac distance."""

    first_index = get_sign_index(first_moon_sign)
    second_index = get_sign_index(second_moon_sign)

    return (second_index - first_index) % 12 + 1


def get_bhakoot_relationship(
    first_moon_sign: str,
    second_moon_sign: str
) -> tuple[int, int]:
    """Return the normalized bidirectional relationship."""

    forward = calculate_sign_distance(
        first_moon_sign,
        second_moon_sign
    )

    reverse = calculate_sign_distance(
        second_moon_sign,
        first_moon_sign
    )

    return min(forward, reverse), max(forward, reverse)


def calculate_bhakoot(
    first_moon_sign: str,
    second_moon_sign: str
) -> KootaScore:
    """Calculate provisional traditional Bhakoot scoring."""

    relationship = get_bhakoot_relationship(
        first_moon_sign,
        second_moon_sign
    )

    unfavorable = (
        relationship in UNFAVORABLE_RELATIONSHIPS
    )

    score = 0.0 if unfavorable else 7.0

    classification = (
        "Traditionally unfavorable"
        if unfavorable
        else "Traditionally favorable"
    )

    return KootaScore(
        name="Bhakoot",
        score=score,
        explanation=(
            f"Moon signs: {first_moon_sign} "
            f"and {second_moon_sign}. "
            f"Zodiac relationship: "
            f"{relationship[0]}-{relationship[1]}. "
            f"Classification: {classification}. "
            f"Provisional Bhakoot score: {score}/7. "
            "Not a scientifically validated prediction "
            "of relationship success."
        )
    )
