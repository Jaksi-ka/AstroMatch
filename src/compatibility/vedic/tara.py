from types import MappingProxyType

from src.astrology.nakshatra import NAKSHATRAS
from src.compatibility.vedic.ashtakoota import KootaScore


TARA_CLASSIFICATIONS = MappingProxyType({
    1: "Janma",
    2: "Sampat",
    3: "Vipat",
    4: "Kshema",
    5: "Pratyari",
    6: "Sadhaka",
    7: "Naidhana",
    8: "Mitra",
    0: "Parama Mitra",
})


FAVORABLE_REMAINDERS = frozenset({
    0, 2, 4, 6, 8
})


def get_nakshatra_index(nakshatra: str) -> int:
    """Return the zero-based Nakshatra index."""

    if not isinstance(nakshatra, str):
        raise ValueError("Nakshatra must be a string")

    normalized = nakshatra.strip().casefold()

    for index, name in enumerate(NAKSHATRAS):
        if name.casefold() == normalized:
            return index

    raise ValueError("Invalid Nakshatra")


def calculate_tara_distance(
    first_nakshatra: str,
    second_nakshatra: str
) -> int:
    """Calculate inclusive circular Nakshatra distance."""

    first_index = get_nakshatra_index(first_nakshatra)
    second_index = get_nakshatra_index(second_nakshatra)

    return (second_index - first_index) % 27 + 1


def calculate_directional_tara(
    first_nakshatra: str,
    second_nakshatra: str
) -> tuple[str, float]:

    distance = calculate_tara_distance(
        first_nakshatra,
        second_nakshatra
    )

    remainder = distance % 9

    classification = TARA_CLASSIFICATIONS[remainder]

    score = (
        1.5 if remainder in FAVORABLE_REMAINDERS
        else 0.0
    )

    return classification, score


def calculate_tara(
    first_nakshatra: str,
    second_nakshatra: str
) -> KootaScore:
    """Calculate bidirectional traditional Tara score."""

    forward_class, forward_score = (
        calculate_directional_tara(
            first_nakshatra,
            second_nakshatra
        )
    )

    reverse_class, reverse_score = (
        calculate_directional_tara(
            second_nakshatra,
            first_nakshatra
        )
    )

    total = forward_score + reverse_score

    return KootaScore(
        name="Tara",
        score=total,
        explanation=(
            f"Forward Tara: {forward_class} "
            f"({forward_score}/1.5). "
            f"Reverse Tara: {reverse_class} "
            f"({reverse_score}/1.5). "
            f"Traditional Tara score: {total}/3. "
            "Not a scientifically validated prediction "
            "of relationship success."
        )
    )
