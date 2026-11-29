"""Warehouse profile: ATL (Atlanta). Pick-path ordering, cut-off times and capacity."""
from datetime import time

CODE = "ATL"
CITY = "Atlanta"
CUTOFF = time(15, 45)
DAILY_CAPACITY = 2500
AISLES = ['A1', 'A2', 'A3', 'B1', 'B2', 'B3', 'C1', 'C2', 'C3', 'D1', 'D2', 'D3', 'E1', 'E2']
ZONE_MAP = [('V4', 'Z4'), ('D4', 'Z8'), ('E7', 'Z1'), ('P9', 'Z6'), ('T3', 'Z6'), ('D5', 'Z6'), ('W9', 'Z7')]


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
    return "Z7"


def can_ship_today(created_local_time, units_today: int, units: int) -> bool:
    return created_local_time <= CUTOFF and units_today + units <= DAILY_CAPACITY
