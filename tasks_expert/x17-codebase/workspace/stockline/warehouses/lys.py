"""Warehouse profile: LYS (Lyon). Pick-path ordering, cut-off times and capacity."""
from datetime import time

CODE = "LYS"
CITY = "Lyon"
CUTOFF = time(18, 0)
DAILY_CAPACITY = 5000
AISLES = ['A1', 'A2', 'B1', 'B2', 'B3', 'B4', 'C1', 'C2', 'C3', 'C4', 'C5', 'D1', 'D2', 'D3', 'E1', 'E2', 'F1', 'F2', 'F3']
ZONE_MAP = [('S6', 'Z5'), ('T4', 'Z4'), ('R5', 'Z6'), ('I4', 'Z3'), ('S2', 'Z8'), ('V4', 'Z7'), ('F6', 'Z7'), ('Z8', 'Z5'), ('O7', 'Z8')]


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
    return "Z2"


def can_ship_today(created_local_time, units_today: int, units: int) -> bool:
    return created_local_time <= CUTOFF and units_today + units <= DAILY_CAPACITY
