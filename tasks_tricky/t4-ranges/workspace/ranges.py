"""Helpers for sorted lists (may contain duplicates; ascending)."""

def first_ge(xs, x):
    """Index of the first element >= x, or len(xs) if none."""
    lo, hi = 0, len(xs) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if xs[mid] < x:
            lo = mid + 1
        else:
            hi = mid
    return lo

def last_le(xs, x):
    """Index of the last element <= x, or -1 if none."""
    lo, hi = 0, len(xs)
    while lo < hi:
        mid = (lo + hi) // 2
        if xs[mid] < x:
            lo = mid + 1
        else:
            hi = mid
    return lo - 1

def count_between(xs, lo, hi):
    """Number of elements v with lo <= v < hi (0 if lo >= hi)."""
    return last_le(xs, hi) - first_ge(xs, lo) + 1
