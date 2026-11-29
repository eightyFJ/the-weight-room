"""Warehouse profile: DFW (Dallas). Pick-path ordering, cut-off times and capacity."""
from datetime import time

CODE = "DFW"
CITY = "Dallas"
CUTOFF = time(14, 30)
DAILY_CAPACITY = 800
AISLES = ['A1', 'A2', 'A3', 'A4', 'A5', 'B1', 'B2', 'B3', 'B4', 'C1', 'C2', 'C3', 'D1', 'D2', 'D3']
ZONE_MAP = [('R5', 'Z2'), ('G4', 'Z7'), ('S6', 'Z4'), ('V5', 'Z7'), ('O3', 'Z2'), ('Z1', 'Z3'), ('U4', 'Z8'), ('L1', 'Z4')]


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
