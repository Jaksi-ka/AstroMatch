from datetime import date, time, datetime, timezone
from zoneinfo import ZoneInfo

from timezonefinder import TimezoneFinder


finder = TimezoneFinder()


def detect_timezone(latitude: float, longitude: float) -> str:
    if not -90 <= latitude <= 90:
        raise ValueError("Invalid latitude")

    if not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude")

    timezone_name = finder.timezone_at(
        lat=latitude,
        lng=longitude
    )

    if timezone_name is None:
        raise ValueError("Unable to determine timezone")

    return timezone_name


def convert_to_utc(
    birth_date: date,
    birth_time: time,
    timezone_name: str
) -> datetime:

    if birth_time is None:
        raise ValueError("Birth time is required")

    if birth_time.tzinfo is not None:
        raise ValueError("Expected a local birth time")

    local_time = datetime.combine(birth_date, birth_time)
    zone = ZoneInfo(timezone_name)

    candidates = set()

    for fold in (0, 1):
        aware = local_time.replace(tzinfo=zone, fold=fold)
        utc_time = aware.astimezone(timezone.utc)

        if utc_time.astimezone(zone).replace(
            tzinfo=None
        ) == local_time:
            candidates.add(utc_time)

    if not candidates:
        raise ValueError("Nonexistent local birth time")

    if len(candidates) > 1:
        raise ValueError("Ambiguous local birth time")

    return candidates.pop()
