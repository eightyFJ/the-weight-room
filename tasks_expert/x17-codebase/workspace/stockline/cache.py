"""A tiny in-process memoisation helper used for slow lookups."""
import functools

_REGISTRY = []


def memoize(key=None):
    """Decorator. `key(*args, **kwargs)` builds the cache key (defaults to the positional args)."""
    def deco(fn):
        store = {}

        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            k = key(*args, **kwargs) if key else args
            if k not in store:
                store[k] = fn(*args, **kwargs)
            return store[k]

        wrapper.cache = store
        wrapper.cache_clear = store.clear
        _REGISTRY.append(store)
        return wrapper
    return deco


def clear_all():
    for store in _REGISTRY:
        store.clear()
