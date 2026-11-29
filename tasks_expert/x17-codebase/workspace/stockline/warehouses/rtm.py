"""Warehouse profile: RTM (Rotterdam). Pick-path ordering, cut-off times and capacity."""
from datetime import time

CODE = "RTM"
CITY = "Rotterdam"
CUTOFF = time(15, 45)
DAILY_CAPACITY = 2500
AISLES = ['A1', 'A2', 'B1', 'B2', 'B3', 'B4', 'C1', 'C2', 'C3', 'D1', 'D2', 'D3', 'D4', 'E1', 'E2', 'E3']
ZONE_MAP = [('J9', 'Z8'), ('K1', 'Z3'), ('O5', 'Z1'), ('O2', 'Z5'), ('S2', 'Z7'), ('W9', 'Z8'), ('L1', 'Z1'), ('W5', 'Z4'), ('N3', 'Z2')]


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
