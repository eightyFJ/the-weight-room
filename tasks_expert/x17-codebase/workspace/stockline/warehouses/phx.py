"""Warehouse profile: PHX (Tolleson). Pick-path ordering, cut-off times and capacity."""
from datetime import time

CODE = "PHX"
CITY = "Tolleson"
CUTOFF = time(13, 30)
DAILY_CAPACITY = 5000
AISLES = ['A1', 'A2', 'A3', 'A4', 'B1', 'B2', 'B3', 'C1', 'C2', 'C3', 'D1', 'D2']
ZONE_MAP = [('B2', 'Z7'), ('U1', 'Z7'), ('Q1', 'Z6'), ('J6', 'Z3'), ('O7', 'Z3')]


def aisle_of(sku: str) -> str:
    return AISLES[sum(map(ord, sku)) % len(AISLES)]


def pick_path(skus):
    """Order SKUs by aisle in walking order, then by SKU."""
    order = {a: i for i, a in enumerate(AISLES)}
    return sorted(skus, key=lambda s: (order[aisle_of(s)], s))


def zone_for(postcode: str) -> str:
    for prefix, zone in ZONE_MAP:
        if postcode.upper().startswith(prefix):
            return zone
    return "Z1"


def can_ship_today(created_local_time, units_today: int, units: int) -> bool:
    return created_local_time <= CUTOFF and units_today + units <= DAILY_CAPACITY
