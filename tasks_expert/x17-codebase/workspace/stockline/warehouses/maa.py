"""Warehouse profile: MAA (Chennai). Pick-path ordering, cut-off times and capacity."""
from datetime import time

CODE = "MAA"
CITY = "Chennai"
CUTOFF = time(18, 45)
DAILY_CAPACITY = 2500
AISLES = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2', 'C3', 'C4', 'C5', 'D1', 'D2', 'D3', 'D4', 'D5', 'E1', 'E2', 'E3', 'E4', 'E5', 'F1', 'F2', 'F3', 'F4']
ZONE_MAP = [('U9', 'Z4'), ('W9', 'Z5'), ('M6', 'Z4'), ('L6', 'Z5'), ('T4', 'Z7')]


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
    return "Z4"


def can_ship_today(created_local_time, units_today: int, units: int) -> bool:
    return created_local_time <= CUTOFF and units_today + units <= DAILY_CAPACITY
