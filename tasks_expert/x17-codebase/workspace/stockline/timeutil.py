"""Time helpers. Tenants store local wall-clock times; offsets look like "+05:30" or "-05:00"."""
from datetime import datetime, timedelta


def parse_offset(text: str) -> timedelta:
    sign = -1 if text.startswith("-") else 1
    hh, mm = text.lstrip("+-").split(":")
    return sign * timedelta(hours=int(hh)) + timedelta(minutes=int(mm))


def local_to_utc(local: datetime, offset: str) -> datetime:
    """Naive local time in the given offset -> naive UTC."""
    return local - parse_offset(offset)


def utc_to_local(utc: datetime, offset: str) -> datetime:
    return utc + parse_offset(offset)


def parse_local(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%d %H:%M")


def month_key(dt: datetime) -> str:
    return f"{dt.year:04d}-{dt.month:02d}"
