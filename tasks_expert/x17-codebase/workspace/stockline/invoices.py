"""Invoices: one per order, priced with the same quote logic as the reports."""
from decimal import Decimal
from .pricing import quote
from .money import round_money
from .catalog import describe


def invoice(order) -> dict:
    lines = []
    total = Decimal("0")
    for l in order.lines:
        amount = quote(l.sku, l.qty, order.tenant)
        lines.append({"sku": l.sku, "description": describe(l.sku), "qty": l.qty, "amount": amount})
        total += amount
    return {"order_id": order.order_id, "tenant": order.tenant, "lines": lines, "total": round_money(total)}


def invoice_total(orders, tenant: str, month: str) -> Decimal:
    from .timeutil import month_key
    return sum((invoice(o)["total"] for o in orders if o.tenant == tenant and month_key(o.created) == month),
               Decimal("0"))
