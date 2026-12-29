from dataclasses import dataclass

from src.astrology.zodiac import get_zodiac_sign
from src.astrology.nakshatra import calculate_nakshatra

from src.compatibility.vedic.ashtakoota import (
    AshtakootaResult,
)

from src.compatibility.vedic.varna import calculate_varna
from src.compatibility.vedic.vashya import calculate_vashya
from src.compatibility.vedic.tara import calculate_tara
from src.compatibility.vedic.yoni import calculate_yoni

from src.compatibility.vedic.graha_maitri import (
    calculate_graha_maitri,
)

from src.compatibility.vedic.gana import calculate_gana
from src.compatibility.vedic.bhakoot import calculate_bhakoot
from src.compatibility.vedic.nadi import calculate_nadi


@dataclass(frozen=True)
class VedicMoonProfile:
    moon_longitude: float
    moon_sign: str
    nakshatra: str
    pada: int


def extract_moon_profile(
    moon_longitude: float
) -> VedicMoonProfile:
    """Extract features from a sidereal Moon longitude."""

    nakshatra = calculate_nakshatra(moon_longitude)

    return VedicMoonProfile(
        moon_longitude=nakshatra.longitude,
        moon_sign=get_zodiac_sign(nakshatra.longitude),
        nakshatra=nakshatra.name,
        pada=nakshatra.pada,
    )


def calculate_ashtakoota(
    groom_moon_longitude: float,
    bride_moon_longitude: float,
    yoni_matrix: tuple[tuple[float, ...], ...],
) -> AshtakootaResult:
    """Combine all eight provisional Vedic scoring modules."""

    groom = extract_moon_profile(
        groom_moon_longitude
    )

    bride = extract_moon_profile(
        bride_moon_longitude
    )

    scores = (
        calculate_varna(
            groom.moon_sign,
            bride.moon_sign,
        ),

        calculate_vashya(
            groom.moon_longitude,
            bride.moon_longitude,
        ),

        calculate_tara(
            groom.nakshatra,
            bride.nakshatra,
        ),

        calculate_yoni(
            groom.nakshatra,
            bride.nakshatra,
            yoni_matrix,
        ),

        calculate_graha_maitri(
            groom.moon_sign,
            bride.moon_sign,
        ),

        calculate_gana(
            groom.nakshatra,
            bride.nakshatra,
        ),

        calculate_bhakoot(
            groom.moon_sign,
            bride.moon_sign,
        ),

        calculate_nadi(
            groom.nakshatra,
            bride.nakshatra,
        ),
    )

    return AshtakootaResult(scores=scores)
