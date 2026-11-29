"""Delivery scheduling: due dates, overdue detection, dispatch waves."""
from datetime import datetime, timedelta
from .timeutil import parse_offset, local_to_utc


def overdue_orders(orders, cfg: dict, now_utc: datetime):
    """Orders whose deadline has passed at `now_utc` (naive UTC).

    `order.due` is naive local time in the tenant's `utc_offset`. An order is overdue when the current time is
    strictly after its due time. Shipped orders are never overdue.
    """
    return [o for o in orders if not o.shipped and now_utc > o.due]


def due_within(orders, cfg: dict, now_utc: datetime, hours: int):
    """Unshipped orders due in the next `hours` hours (not yet overdue)."""
    horizon = now_utc + timedelta(hours=hours)
    out = []
    for o in orders:
        if o.shipped:
            continue
        due = local_to_utc(o.due, cfg["utc_offset"])
        if now_utc <= due <= horizon:
            out.append(o)
    return out


def dispatch_waves(orders, wave_minutes: int = 90):
    """Group orders into dispatch waves by created time (local), each wave `wave_minutes` long."""
    waves = {}
    for o in sorted(orders, key=lambda x: x.created):
        start = o.created.replace(minute=0, second=0, microsecond=0)
        idx = (o.created - start).seconds // 60 // wave_minutes
        waves.setdefault((start, idx), []).append(o)
    return [waves[k] for k in sorted(waves)]
