from types import MappingProxyType

from src.astrology.nakshatra import NAKSHATRAS
from src.compatibility.vedic.tara import get_nakshatra_index
from src.compatibility.vedic.ashtakoota import KootaScore


GANA_GROUPS = MappingProxyType({
    "Deva": (
        "Ashwini",
        "Mrigashira",
        "Punarvasu",
        "Pushya",
        "Hasta",
        "Swati",
        "Anuradha",
        "Shravana",
        "Revati",
    ),
    "Manushya": (
        "Bharani",
        "Rohini",
        "Ardra",
        "Purva Phalguni",
        "Uttara Phalguni",
        "Purva Ashadha",
        "Uttara Ashadha",
        "Purva Bhadrapada",
        "Uttara Bhadrapada",
    ),
    "Rakshasa": (
        "Krittika",
        "Ashlesha",
        "Magha",
        "Chitra",
        "Vishakha",
        "Jyeshtha",
        "Mula",
        "Dhanishta",
        "Shatabhisha",
    ),
})


GANA_BY_NAKSHATRA = MappingProxyType({
    nakshatra: gana
    for gana, nakshatras in GANA_GROUPS.items()
    for nakshatra in nakshatras
})


GANA_CATEGORIES = (
    "Deva",
    "Manushya",
    "Rakshasa",
)


# Provisional directional scoring convention.
# Rows represent groom and columns represent bride.
# Requires independent source verification.
GANA_MATRIX = (
    (6, 6, 0),
    (5, 6, 0),
    (1, 0, 6),
)


def get_gana(nakshatra: str) -> str:
    """Return the traditional Gana classification."""

    index = get_nakshatra_index(nakshatra)
    canonical_name = NAKSHATRAS[index]

    return GANA_BY_NAKSHATRA[canonical_name]


def calculate_gana(
    groom_nakshatra: str,
    bride_nakshatra: str
) -> KootaScore:
    """Calculate directional traditional Gana scoring."""

    groom_gana = get_gana(groom_nakshatra)
    bride_gana = get_gana(bride_nakshatra)

    groom_index = GANA_CATEGORIES.index(groom_gana)
    bride_index = GANA_CATEGORIES.index(bride_gana)

    score = GANA_MATRIX[groom_index][bride_index]

    return KootaScore(
        name="Gana",
        score=score,
        explanation=(
            f"Traditional classifications: "
            f"{groom_gana} and {bride_gana}. "
            f"Provisional directional Gana score: {score}/6. "
            "These symbolic categories are not "
            "scientifically validated personality types "
            "or predictions of relationship success."
        )
    )
