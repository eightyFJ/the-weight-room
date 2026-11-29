"""Warehouse profile: NJ1 (Newark). Pick-path ordering, cut-off times and capacity."""
from datetime import time

CODE = "NJ1"
CITY = "Newark"
CUTOFF = time(13, 0)
DAILY_CAPACITY = 800
AISLES = ['A1', 'A2', 'A3', 'B1', 'B2', 'B3', 'C1', 'C2', 'D1', 'D2', 'D3', 'D4', 'D5', 'E1', 'E2', 'E3', 'E4', 'E5', 'F1', 'F2', 'F3']
ZONE_MAP = [('A9', 'Z3'), ('N6', 'Z5'), ('C9', 'Z6'), ('R9', 'Z4'), ('N8', 'Z2'), ('P4', 'Z4'), ('N2', 'Z4'), ('R4', 'Z6')]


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
