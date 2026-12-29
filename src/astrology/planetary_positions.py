from dataclasses import dataclass
from math import isfinite
from threading import Lock

import swisseph as swe


PLANETS = {
    "Sun": swe.SUN,
    "Moon": swe.MOON,
    "Mercury": swe.MERCURY,
    "Venus": swe.VENUS,
    "Mars": swe.MARS,
    "Jupiter": swe.JUPITER,
    "Saturn": swe.SATURN,
    "Uranus": swe.URANUS,
    "Neptune": swe.NEPTUNE,
    "Pluto": swe.PLUTO,
    "Rahu": swe.MEAN_NODE,
}

EPHEMERIS_LOCK = Lock()


@dataclass(frozen=True)
class PlanetPosition:
    name: str
    longitude: float
    latitude: float
    distance: float
    speed: float
    retrograde: bool


def calculate_planetary_positions(
    julian_day: float,
    zodiac: str = "sidereal"
) -> dict[str, PlanetPosition]:
    """Calculate geocentric planetary positions."""

    if not isfinite(julian_day):
        raise ValueError("Invalid Julian Day")

    if zodiac not in {"sidereal", "tropical"}:
        raise ValueError("Unsupported zodiac system")

    flags = swe.FLG_MOSEPH | swe.FLG_SPEED
    positions = {}

    with EPHEMERIS_LOCK:
        if zodiac == "sidereal":
            swe.set_sid_mode(swe.SIDM_LAHIRI)
            flags |= swe.FLG_SIDEREAL

        for name, planet_id in PLANETS.items():
            values, returned_flags = swe.calc_ut(
                julian_day,
                planet_id,
                flags
            )

            longitude = values[0] % 360
            speed = values[3]

            positions[name] = PlanetPosition(
                name=name,
                longitude=longitude,
                latitude=values[1],
                distance=values[2],
                speed=speed,
                retrograde=speed < 0
            )

    rahu = positions["Rahu"]

    positions["Ketu"] = PlanetPosition(
        name="Ketu",
        longitude=(rahu.longitude + 180) % 360,
        latitude=-rahu.latitude,
        distance=rahu.distance,
        speed=rahu.speed,
        retrograde=rahu.retrograde
    )

    return positions
