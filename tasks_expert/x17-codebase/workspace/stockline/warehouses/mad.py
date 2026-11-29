"""Warehouse profile: MAD (Getafe). Pick-path ordering, cut-off times and capacity."""
from datetime import time

CODE = "MAD"
CITY = "Getafe"
CUTOFF = time(14, 0)
DAILY_CAPACITY = 2500
AISLES = ['A1', 'A2', 'A3', 'B1', 'B2', 'B3', 'B4', 'C1', 'C2', 'C3', 'D1', 'D2', 'D3', 'D4', 'D5', 'E1', 'E2', 'E3']
ZONE_MAP = [('S7', 'Z6'), ('B8', 'Z1'), ('T1', 'Z8'), ('I2', 'Z7'), ('X7', 'Z8')]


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
    return "Z8"


def can_ship_today(created_local_time, units_today: int, units: int) -> bool:
    return created_local_time <= CUTOFF and units_today + units <= DAILY_CAPACITY
