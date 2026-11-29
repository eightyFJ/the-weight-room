"""Product catalogue and per-tenant contract prices."""
from decimal import Decimal
from .catalog_data import BASE_PRICES, CONTRACT_PRICES, DESCRIPTIONS


class UnknownSku(KeyError):
    pass


def price_for(sku: str, tenant: str) -> Decimal:
    """Unit price for `sku` for `tenant`: the tenant's contract price if there is one, else the list price."""
    if sku not in BASE_PRICES:
        raise UnknownSku(sku)
    return Decimal(CONTRACT_PRICES.get(tenant, {}).get(sku, BASE_PRICES[sku]))


def describe(sku: str) -> str:
    return DESCRIPTIONS.get(sku, sku)


def all_skus():
    return sorted(BASE_PRICES)
