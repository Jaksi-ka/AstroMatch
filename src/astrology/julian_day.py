from datetime import datetime, timezone

import swisseph as swe


def datetime_to_julian_day(utc_datetime: datetime) -> float:
    """Convert a timezone-aware datetime to Julian Day UT."""

    if utc_datetime.utcoffset() is None:
        raise ValueError("Timezone-aware datetime is required")

    utc_datetime = utc_datetime.astimezone(timezone.utc)

    decimal_hour = (
        utc_datetime.hour
        + utc_datetime.minute / 60
        + utc_datetime.second / 3600
        + utc_datetime.microsecond / 3600000000
    )

    return float(
        swe.julday(
            utc_datetime.year,
            utc_datetime.month,
            utc_datetime.day,
            decimal_hour,
            swe.GREG_CAL
        )
    )
