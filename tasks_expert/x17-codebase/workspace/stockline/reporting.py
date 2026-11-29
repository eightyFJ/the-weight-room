"""Monthly stock/revenue report. Walks order lines page by page (the real data set is large)."""
from decimal import Decimal
from .config import load_config
from .pagination import iter_pages
from .pricing import quote
from .timeutil import month_key


def order_lines_for_month(orders, month: str):
    rows = []
    for o in sorted(orders, key=lambda x: (x.created, x.order_id)):
        if month_key(o.created) != month:
            continue
        for line in o.lines:
            rows.append((o.order_id, line.sku, line.qty))
    return rows


def monthly_report(tenant: str, orders, month: str) -> dict:
    """{'tenant', 'month', 'lines', 'units', 'total'} for one tenant and month; total is a Decimal."""
    cfg = load_config(tenant)
    rows = order_lines_for_month([o for o in orders if o.tenant == tenant], month)
    total = Decimal("0")
    units = n = 0
    for page in iter_pages(rows, cfg["page_size"]):
        for _order_id, sku, qty in page:
            total += quote(sku, qty, tenant)
            units += qty
            n += 1
    return {"tenant": tenant, "month": month, "lines": n, "units": units, "total": total}


def api_orders_page(orders, page: int, cfg: dict):
    from .pagination import paginate
    ordered = sorted(orders, key=lambda o: (o.created, o.order_id))
    return paginate(ordered, page, cfg["page_size"])
