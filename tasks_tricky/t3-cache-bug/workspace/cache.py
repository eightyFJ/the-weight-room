"""Tiny memoisation helper used across the billing code."""
_store = {}

def memoize(fn):
    def wrapper(*args, **kwargs):
        key = args
        if key not in _store:
            _store[key] = fn(*args, **kwargs)
        return _store[key]
    return wrapper
