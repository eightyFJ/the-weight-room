"""Stock levels, reservations and FIFO lot picking."""
from collections import defaultdict
from .models import StockLevel


class OutOfStock(Exception):
    pass


class Inventory:
    def __init__(self):
        self._levels = {}
        self._lots = defaultdict(list)   # (sku, wh) -> [(lot_id, qty)] oldest first

    def receive(self, sku, warehouse, qty, lot_id):
        if qty <= 0:
            raise ValueError("qty must be positive")
        lvl = self._levels.setdefault((sku, warehouse), StockLevel(sku, warehouse, 0))
        lvl.on_hand += qty
        self._lots[(sku, warehouse)].append([lot_id, qty])

    def level(self, sku, warehouse) -> StockLevel:
        return self._levels.get((sku, warehouse), StockLevel(sku, warehouse, 0))

    def reserve(self, sku, warehouse, qty):
        lvl = self.level(sku, warehouse)
        if lvl.available < qty:
            raise OutOfStock(f"{sku}@{warehouse}: {lvl.available} < {qty}")
        lvl.reserved += qty
        self._levels[(sku, warehouse)] = lvl

    def release(self, sku, warehouse, qty):
        lvl = self.level(sku, warehouse)
        lvl.reserved = max(0, lvl.reserved - qty)

    def pick(self, sku, warehouse, qty):
        """Remove qty from the oldest lots first; returns [(lot_id, qty)]."""
        lvl = self.level(sku, warehouse)
        if lvl.on_hand < qty:
            raise OutOfStock(sku)
        picked, need = [], qty
        lots = self._lots[(sku, warehouse)]
        while need:
            lot = lots[0]
            take = min(need, lot[1])
            picked.append((lot[0], take))
            lot[1] -= take
            need -= take
            if lot[1] == 0:
                lots.pop(0)
        lvl.on_hand -= qty
        lvl.reserved = max(0, lvl.reserved - qty)
        return picked

    def total_on_hand(self, sku):
        return sum(l.on_hand for (s, _), l in self._levels.items() if s == sku)
