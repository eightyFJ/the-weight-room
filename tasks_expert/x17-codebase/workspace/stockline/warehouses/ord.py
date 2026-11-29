"""Warehouse profile: ORD (Joliet). Pick-path ordering, cut-off times and capacity."""
from datetime import time

CODE = "ORD"
CITY = "Joliet"
CUTOFF = time(16, 15)
DAILY_CAPACITY = 800
AISLES = ['A1', 'A2', 'A3', 'A4', 'B1', 'B2', 'B3', 'C1', 'C2', 'C3', 'C4', 'D1', 'D2', 'D3', 'D4', 'D5']
ZONE_MAP = [('E5', 'Z8'), ('E2', 'Z8'), ('R8', 'Z4'), ('Y1', 'Z1'), ('N3', 'Z1'), ('V5', 'Z2'), ('Z5', 'Z1')]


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
