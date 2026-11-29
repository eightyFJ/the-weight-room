"""Warehouse profile: LEJ (Leipzig). Pick-path ordering, cut-off times and capacity."""
from datetime import time

CODE = "LEJ"
CITY = "Leipzig"
CUTOFF = time(13, 45)
DAILY_CAPACITY = 2500
AISLES = ['A1', 'A2', 'A3', 'B1', 'B2', 'B3', 'B4', 'B5', 'C1', 'C2', 'C3', 'C4', 'C5']
ZONE_MAP = [('V4', 'Z6'), ('R4', 'Z5'), ('L3', 'Z4'), ('P2', 'Z8'), ('Y3', 'Z6'), ('T1', 'Z5'), ('I3', 'Z8'), ('M4', 'Z4'), ('T8', 'Z4')]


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
    return "Z6"


def can_ship_today(created_local_time, units_today: int, units: int) -> bool:
    return created_local_time <= CUTOFF and units_today + units <= DAILY_CAPACITY
