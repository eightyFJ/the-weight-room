"""Tenant configuration: library defaults, merged with each tenant's settings and optional overrides."""

DEFAULTS = {
    "currency": "EUR",
    "locale": "en_GB",
    "utc_offset": "+00:00",
    "page_size": 25,
    "rounding": "half_up",
    "discounts": {"bulk_threshold": 100, "bulk_pct": 5},
    "features": {"backorders": False, "audit": True, "carrier_quotes": True},
    "carriers": {"preferred": "parcelnet", "fallback": "roadline"},
}

TENANTS = {
    "acme": {"currency": "USD", "locale": "en_US", "utc_offset": "-05:00",
             "discounts": {"bulk_pct": 12}, "features": {"backorders": True}},
    "bolt": {"currency": "INR", "locale": "en_IN", "utc_offset": "+05:30"},
    "cobalt": {"currency": "GBP", "utc_offset": "+00:00", "discounts": {"bulk_threshold": 50}},
    "dynamo": {"currency": "CAD", "locale": "en_CA", "utc_offset": "-03:30"},
}


def _merge(base: dict, over: dict) -> dict:
    """Recursively merge `over` into `base` (in place) and return base."""
    for key, value in over.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _merge(base[key], value)
        else:
            base[key] = value
    return base


def load_config(tenant: str, overrides: dict = None) -> dict:
    """Effective configuration for `tenant`: DEFAULTS, then the tenant's settings, then `overrides`."""
    cfg = dict(DEFAULTS)
    _merge(cfg, TENANTS.get(tenant, {}))
    if overrides:
        _merge(cfg, overrides)
    cfg["tenant"] = tenant
    return cfg


def known_tenants():
    return sorted(TENANTS)
