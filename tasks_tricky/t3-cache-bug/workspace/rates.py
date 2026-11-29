from datetime import date
from cache import memoize

CALLS = {"fx": 0, "tax": 0}

# pretend these are slow remote lookups
_FX = {("USD", date(2026, 3, 1)): 0.90, ("USD", date(2026, 3, 2)): 0.95, ("GBP", date(2026, 3, 1)): 1.15,
       ("GBP", date(2026, 3, 2)): 1.20}
_TAX = {"USD": 0.10, "GBP": 0.20, "EUR": 0.19}

@memoize
def fx_rate(currency, day=date(2026, 3, 1)):
    CALLS["fx"] += 1
    return 1.0 if currency == "EUR" else _FX[(currency, day)]

@memoize
def tax_rate(currency):
    CALLS["tax"] += 1
    return _TAX[currency]
