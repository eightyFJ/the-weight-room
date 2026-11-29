"""Warehouse profile: LHR (Slough). Pick-path ordering, cut-off times and capacity."""
from datetime import time

CODE = "LHR"
CITY = "Slough"
CUTOFF = time(13, 15)
DAILY_CAPACITY = 800
AISLES = ['A1', 'A2', 'B1', 'B2', 'B3', 'B4', 'C1', 'C2', 'C3', 'C4', 'C5', 'D1', 'D2', 'D3']
ZONE_MAP = [('N5', 'Z3'), ('I6', 'Z6'), ('E5', 'Z1'), ('X5', 'Z3'), ('P1', 'Z1'), ('O4', 'Z4')]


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
