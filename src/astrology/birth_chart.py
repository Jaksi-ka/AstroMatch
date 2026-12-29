from dataclasses import dataclass

from src.birth_profile import BirthProfile

from src.astrology.geocoding import get_birth_location
from src.astrology.timezone import (
    detect_timezone,
    convert_to_utc,
)
from src.astrology.julian_day import datetime_to_julian_day
from src.astrology.planetary_positions import (
    PlanetPosition,
    calculate_planetary_positions,
)
from src.astrology.zodiac import (
    ZodiacPosition,
    get_zodiac_position,
)
from src.astrology.nakshatra import (
    NakshatraPosition,
    calculate_nakshatra,
)
from src.astrology.ascendant import (
    AscendantPosition,
    calculate_ascendant,
)
from src.astrology.houses import (
    HousePosition,
    calculate_houses,
    assign_planets_to_houses,
)
from src.astrology.aspects import (
    PlanetaryAspect,
    calculate_chart_aspects,
)


@dataclass(frozen=True)
class BirthChart:
    name: str
    zodiac: str
    house_system: str
    latitude: float
    longitude: float
    timezone: str
    julian_day: float
    planets: dict[str, PlanetPosition]
    zodiac_positions: dict[str, ZodiacPosition]
    nakshatras: dict[str, NakshatraPosition]
    ascendant: AscendantPosition
    houses: dict[int, HousePosition]
    planetary_houses: dict[str, int]
    aspects: list[PlanetaryAspect]


def generate_birth_chart(
    profile: BirthProfile,
    zodiac: str = "sidereal",
    house_system: str = "whole_sign"
) -> BirthChart:
    """Generate an integrated astrological birth chart."""

    if profile.birth_time is None:
        raise ValueError(
            "Birth time is required for a complete birth chart"
        )

    if zodiac not in {"sidereal", "tropical"}:
        raise ValueError("Unsupported zodiac system")

    if house_system not in {"whole_sign", "equal"}:
        raise ValueError("Unsupported house system")

    location = get_birth_location(profile.birthplace)

    timezone_name = detect_timezone(
        location.latitude,
        location.longitude
    )

    utc_datetime = convert_to_utc(
        profile.birth_date,
        profile.birth_time,
        timezone_name
    )

    julian_day = datetime_to_julian_day(utc_datetime)

    planets = calculate_planetary_positions(
        julian_day, zodiac
    )

    longitudes = {
        name: planet.longitude
        for name, planet in planets.items()
    }

    zodiac_positions = {
        name: get_zodiac_position(longitude)
        for name, longitude in longitudes.items()
    }

    nakshatras = {}

    if zodiac == "sidereal":
        nakshatras = {
            name: calculate_nakshatra(longitude)
            for name, longitude in longitudes.items()
        }

    ascendant = calculate_ascendant(
        julian_day,
        location.latitude,
        location.longitude,
        zodiac
    )

    houses = calculate_houses(
        ascendant.longitude,
        house_system
    )

    planetary_houses = assign_planets_to_houses(
        longitudes,
        ascendant.longitude,
        house_system
    )

    aspects = calculate_chart_aspects(longitudes)

    return BirthChart(
        name=profile.name,
        zodiac=zodiac,
        house_system=house_system,
        latitude=location.latitude,
        longitude=location.longitude,
        timezone=timezone_name,
        julian_day=julian_day,
        planets=planets,
        zodiac_positions=zodiac_positions,
        nakshatras=nakshatras,
        ascendant=ascendant,
        houses=houses,
        planetary_houses=planetary_houses,
        aspects=aspects
    )
