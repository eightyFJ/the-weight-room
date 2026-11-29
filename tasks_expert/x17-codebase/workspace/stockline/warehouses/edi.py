"""Warehouse profile: EDI (Livingston). Pick-path ordering, cut-off times and capacity."""
from datetime import time

CODE = "EDI"
CITY = "Livingston"
CUTOFF = time(13, 45)
DAILY_CAPACITY = 1200
AISLES = ['A1', 'A2', 'B1', 'B2', 'B3', 'B4', 'B5', 'C1', 'C2', 'C3', 'C4']
ZONE_MAP = [('P7', 'Z1'), ('F5', 'Z8'), ('H7', 'Z1'), ('G9', 'Z5'), ('T8', 'Z6'), ('X3', 'Z5'), ('V4', 'Z3'), ('L3', 'Z7')]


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
    return "Z3"


def can_ship_today(created_local_time, units_today: int, units: int) -> bool:
    return created_local_time <= CUTOFF and units_today + units <= DAILY_CAPACITY
