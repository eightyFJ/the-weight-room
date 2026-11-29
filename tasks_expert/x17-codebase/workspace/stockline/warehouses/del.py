"""Warehouse profile: DEL (Gurugram). Pick-path ordering, cut-off times and capacity."""
from datetime import time

CODE = "DEL"
CITY = "Gurugram"
CUTOFF = time(18, 30)
DAILY_CAPACITY = 5000
AISLES = ['A1', 'A2', 'A3', 'A4', 'A5', 'B1', 'B2', 'B3', 'B4', 'C1', 'C2', 'C3', 'C4']
ZONE_MAP = [('N2', 'Z6'), ('R7', 'Z6'), ('J5', 'Z7'), ('K3', 'Z3'), ('H1', 'Z8')]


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
