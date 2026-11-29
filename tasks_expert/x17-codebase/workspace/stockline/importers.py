"""CSV importers for orders and stock."""
import csv
from .models import Order, OrderLine
from .timeutil import parse_local


def read_orders(path):
    """orders.csv: order_id,tenant,created,due,sku,qty,shipped (one row per line; rows of an order are adjacent)."""
    orders = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            o = orders.get(row["order_id"])
            if o is None:
                o = Order(row["order_id"], row["tenant"].strip().lower(), parse_local(row["created"]),
                          parse_local(row["due"]), shipped=row.get("shipped", "").strip().lower() in ("1", "yes", "true"))
                orders[row["order_id"]] = o
            o.lines.append(OrderLine(row["sku"].strip().upper(), int(row["qty"])))
    return list(orders.values())


def read_stock(path, inventory):
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            inventory.receive(row["sku"].strip().upper(), row["warehouse"], int(row["qty"]), row["lot"])
    return inventory
