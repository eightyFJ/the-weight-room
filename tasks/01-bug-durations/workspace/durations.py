import re

UNITS = {"s": 1, "m": 60, "h": 3600, "d": 86400}
_TOKEN = re.compile(r"(\d+)\s*([smhd])")


def parse_duration(text):
    """Parse strings like '1h30m' or '2h 5m 10s' into seconds."""
    text = text.strip()
    total = 0
    for num, unit in _TOKEN.findall(text):
        total += int(num) * UNITS[unit]
    return total


def format_duration(seconds):
    """Format seconds as e.g. '1d2h3m4s', skipping zero parts. 0 -> '0s'."""
    parts = []
    for unit in ["d", "h", "m"]:
        size = UNITS[unit]
        if seconds > size:
            parts.append(f"{seconds // size}{unit}")
            seconds %= size
    if seconds:
        parts.append(f"{seconds}s")
    return "".join(parts)
