from dataclasses import dataclass
from functools import lru_cache

from geopy.geocoders import Nominatim
from geopy.exc import GeocoderServiceError
from geopy.extra.rate_limiter import RateLimiter


@dataclass(frozen=True)
class BirthLocation:
    address: str
    latitude: float
    longitude: float


geolocator = Nominatim(
    user_agent="astromatch-jaksi-ka",
    timeout=10
)

geocode = RateLimiter(
    geolocator.geocode,
    min_delay_seconds=1,
    max_retries=0,
    swallow_exceptions=False
)


@lru_cache(maxsize=256)
def get_birth_location(birthplace: str) -> BirthLocation:
    birthplace = birthplace.strip()

    if not birthplace:
        raise ValueError("Birthplace cannot be empty")

    try:
        location = geocode(birthplace)

    except GeocoderServiceError as exc:
        raise RuntimeError(
            "Location service is currently unavailable"
        ) from exc

    if location is None:
        raise ValueError(
            f"Birthplace not found: {birthplace}"
        )

    return BirthLocation(
        address=location.address,
        latitude=float(location.latitude),
        longitude=float(location.longitude)
    )
