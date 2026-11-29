"""Warehouse profile: HAM (Hamburg). Pick-path ordering, cut-off times and capacity."""
from datetime import time

CODE = "HAM"
CITY = "Hamburg"
CUTOFF = time(17, 45)
DAILY_CAPACITY = 1200
AISLES = ['A1', 'A2', 'A3', 'A4', 'B1', 'B2', 'B3', 'B4', 'B5', 'C1', 'C2', 'C3', 'C4', 'D1', 'D2', 'D3', 'D4', 'D5', 'E1', 'E2', 'F1', 'F2']
ZONE_MAP = [('I7', 'Z1'), ('Q8', 'Z4'), ('P2', 'Z5'), ('M6', 'Z7'), ('R3', 'Z5'), ('A6', 'Z7'), ('F8', 'Z8'), ('R4', 'Z3'), ('T3', 'Z6')]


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
    return "Z5"


def can_ship_today(created_local_time, units_today: int, units: int) -> bool:
    return created_local_time <= CUTOFF and units_today + units <= DAILY_CAPACITY
