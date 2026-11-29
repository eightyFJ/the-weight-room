"""Locale-aware money formatting for reports and invoices."""
from decimal import Decimal
from .money import round_money

SYMBOLS = {"EUR": "€", "USD": "$", "GBP": "£", "INR": "₹"}
GROUPING = {"en_IN": "indian"}


def _group(int_part: str, style: str) -> str:
    if style == "indian" and len(int_part) > 3:
        head, tail = int_part[:-3], int_part[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        return ",".join(groups + [tail])
    out = []
    while len(int_part) > 3:
        out.insert(0, int_part[-3:])
        int_part = int_part[:-3]
    out.insert(0, int_part)
    return ",".join(out)


def fmt_money(amount, currency: str, locale: str = "en_GB") -> str:
    q = round_money(amount)
    sign = "-" if q < 0 else ""
    int_part, frac = f"{abs(q):.2f}".split(".")
    return f"{sign}{SYMBOLS.get(currency, currency + ' ')}{_group(int_part, GROUPING.get(locale, 'western'))}.{frac}"


def fmt_report(report: dict, cfg: dict) -> str:
    return (f"{report['tenant']} {report['month']}: {report['lines']} lines, {report['units']} units, "
            f"{fmt_money(report['total'], cfg['currency'], cfg['locale'])}")
