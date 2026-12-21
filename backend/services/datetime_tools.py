from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


class DateTimeError(ValueError):
    pass


def _valid_local_time(value: datetime, zone: ZoneInfo, fold: int) -> datetime | None:
    """Return a localized datetime only when it round-trips to the same wall time."""
    candidate = value.replace(tzinfo=zone, fold=fold)
    round_trip = candidate.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None)
    return candidate if round_trip == value else None


def convert_timezone(local_datetime: str, from_timezone: str, to_timezone: str):
    try:
        source_zone = ZoneInfo(from_timezone)
        target_zone = ZoneInfo(to_timezone)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise DateTimeError(
            "Use valid IANA time-zone names, such as Asia/Kolkata or Europe/London."
        ) from exc

    try:
        normalized_datetime = local_datetime.strip().replace(" ", "T")
        value = datetime.fromisoformat(normalized_datetime)
    except (AttributeError, TypeError, ValueError) as exc:
        raise DateTimeError("Enter a valid local date and time.") from exc

    if value.tzinfo is not None:
        raise DateTimeError(
            "Enter a local date and time without a UTC offset; choose its source time zone separately."
        )

    first = _valid_local_time(value, source_zone, 0)
    second = _valid_local_time(value, source_zone, 1)
    if first is None and second is None:
        raise DateTimeError(
            "That local time does not exist because the clocks move forward for daylight saving time."
        )

    # During the autumn clock change, a wall time can occur twice. Select the
    # earlier occurrence consistently and disclose that choice in the response.
    ambiguous = first is not None and second is not None and first.utcoffset() != second.utcoffset()
    source = first if first is not None else second
    converted = source.astimezone(target_zone)

    return {
        "source_datetime": source.isoformat(),
        "converted_datetime": converted.isoformat(),
        "from_timezone": from_timezone,
        "to_timezone": to_timezone,
        "source_utc_offset": source.strftime("%z"),
        "target_utc_offset": converted.strftime("%z"),
        "target_weekday": converted.strftime("%A"),
        "converted_display": converted.strftime("%A, %d %B %Y at %I:%M %p"),
        "ambiguous_local_time": ambiguous,
        "ambiguity_note": (
            "This local time occurs twice because of the daylight-saving clock change; "
            "the earlier occurrence was used."
            if ambiguous else None
        ),
    }
