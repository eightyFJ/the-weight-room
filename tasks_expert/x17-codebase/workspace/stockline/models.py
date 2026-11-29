"""Plain data classes used across the service."""
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import List, Optional


@dataclass
class OrderLine:
    sku: str
    qty: int


@dataclass
class Order:
    order_id: str
    tenant: str
    created: datetime          # tenant local time
    due: datetime              # tenant local time (naive, in the tenant's utc_offset)
    lines: List[OrderLine] = field(default_factory=list)
    shipped: bool = False
    carrier: Optional[str] = None
    notes: str = ""

    def units(self) -> int:
        return sum(l.qty for l in self.lines)


@dataclass
class Shipment:
    order_id: str
    carrier: str
    weight_kg: Decimal
    zone: str
    cost: Decimal = Decimal("0")


@dataclass
class StockLevel:
    sku: str
    warehouse: str
    on_hand: int
    reserved: int = 0

    @property
    def available(self) -> int:
        return self.on_hand - self.reserved
