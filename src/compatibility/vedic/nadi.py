from types import MappingProxyType

from src.astrology.nakshatra import NAKSHATRAS
from src.compatibility.vedic.tara import get_nakshatra_index
from src.compatibility.vedic.ashtakoota import KootaScore


NADI_GROUPS = MappingProxyType({
    "Adi": (
        "Ashwini",
        "Ardra",
        "Punarvasu",
        "Uttara Phalguni",
        "Hasta",
        "Jyeshtha",
        "Mula",
        "Shatabhisha",
        "Purva Bhadrapada",
    ),
    "Madhya": (
        "Bharani",
        "Mrigashira",
        "Pushya",
        "Purva Phalguni",
        "Chitra",
        "Anuradha",
        "Purva Ashadha",
        "Dhanishta",
        "Uttara Bhadrapada",
    ),
    "Antya": (
        "Krittika",
        "Rohini",
        "Ashlesha",
        "Magha",
        "Swati",
        "Vishakha",
        "Uttara Ashadha",
        "Shravana",
        "Revati",
    ),
})


NADI_BY_NAKSHATRA = MappingProxyType({
    nakshatra: nadi
    for nadi, nakshatras in NADI_GROUPS.items()
    for nakshatra in nakshatras
})


NADI_CATEGORIES = (
    "Adi",
    "Madhya",
    "Antya",
)


NADI_ALIASES = MappingProxyType({
    "Adi": "Vata",
    "Madhya": "Pitta",
    "Antya": "Kapha",
})


def get_nadi(nakshatra: str) -> str:
    """Return the traditional Nadi classification."""

    index = get_nakshatra_index(nakshatra)
    canonical_name = NAKSHATRAS[index]

    return NADI_BY_NAKSHATRA[canonical_name]


def calculate_nadi(
    first_nakshatra: str,
    second_nakshatra: str
) -> KootaScore:
    """Calculate provisional traditional Nadi scoring."""

    first_nadi = get_nadi(first_nakshatra)
    second_nadi = get_nadi(second_nakshatra)

    same_nadi = first_nadi == second_nadi

    score = 0.0 if same_nadi else 8.0

    classification = (
        "Same Nadi"
        if same_nadi
        else "Different Nadi"
    )

    return KootaScore(
        name="Nadi",
        score=score,
        explanation=(
            f"Traditional Nadi classifications: "
            f"{first_nadi} and {second_nadi}. "
            f"Classification: {classification}. "
            f"Provisional Nadi score: {score}/8. "
            "Not a scientifically validated measure "
            "of relationship success, health, "
            "fertility or genetic compatibility."
        )
    )
