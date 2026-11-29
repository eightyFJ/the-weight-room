"""Money helpers. All amounts are Decimal; rounding is half-up to cents unless a tenant says otherwise."""
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN

CENT = Decimal("0.01")
_MODES = {"half_up": ROUND_HALF_UP, "half_even": ROUND_HALF_EVEN}


def to_money(value) -> Decimal:
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def round_money(value, mode: str = "half_up") -> Decimal:
    return to_money(value).quantize(CENT, rounding=_MODES.get(mode, ROUND_HALF_UP))


def percent_off(amount, pct) -> Decimal:
    amount = to_money(amount)
    return amount * (Decimal(100) - to_money(pct)) / Decimal(100)


def split_evenly(amount, parts: int):
    """Split amount into `parts` cent amounts that add up exactly (first ones get the extra cents)."""
    if parts < 1:
        raise ValueError("parts must be >= 1")
    total = int((round_money(amount) * 100).to_integral_value())
    base, extra = divmod(total, parts)
    return [Decimal(base + (1 if i < extra else 0)) / 100 for i in range(parts)]
