from types import MappingProxyType

from src.compatibility.vedic.ashtakoota import KootaScore


VARNA_BY_SIGN = MappingProxyType({
    "Aries": "Kshatriya",
    "Taurus": "Vaishya",
    "Gemini": "Shudra",
    "Cancer": "Brahmin",
    "Leo": "Kshatriya",
    "Virgo": "Vaishya",
    "Libra": "Shudra",
    "Scorpio": "Brahmin",
    "Sagittarius": "Kshatriya",
    "Capricorn": "Vaishya",
    "Aquarius": "Shudra",
    "Pisces": "Brahmin",
})


VARNA_RANKS = MappingProxyType({
    "Brahmin": 4,
    "Kshatriya": 3,
    "Vaishya": 2,
    "Shudra": 1,
})


def get_varna(moon_sign: str) -> str:
    """Return the traditional Varna category."""

    if not isinstance(moon_sign, str):
        raise ValueError("Moon sign must be a string")

    normalized = moon_sign.strip().title()

    if normalized not in VARNA_BY_SIGN:
        raise ValueError("Invalid Moon sign")

    return VARNA_BY_SIGN[normalized]


def calculate_varna(
    groom_moon_sign: str,
    bride_moon_sign: str
) -> KootaScore:
    """Calculate the conventional directional Varna score."""

    groom_varna = get_varna(groom_moon_sign)
    bride_varna = get_varna(bride_moon_sign)

    groom_rank = VARNA_RANKS[groom_varna]
    bride_rank = VARNA_RANKS[bride_varna]

    score = 1.0 if groom_rank >= bride_rank else 0.0

    explanation = (
        f"Traditional classifications: "
        f"groom={groom_varna}, bride={bride_varna}. "
        f"Directional Varna score: {score}/1. "
        "This historical convention does not measure "
        "human worth or relationship success."
    )

    return KootaScore(
        name="Varna",
        score=score,
        explanation=explanation
    )
