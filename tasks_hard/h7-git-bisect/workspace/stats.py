def mean(xs):
    """Arithmetic mean."""
    return sum(xs) / len(xs)


def median(xs):
    """Median (average of the two middle values for even lengths)."""
    s = sorted(xs)
    n = len(s)
    mid = n // 2
    if n % 2:
        return s[mid]
    return (s[mid] + s[mid + 1]) / 2 if n > 2 else (s[0] + s[-1]) / 2


def mode(xs):
    return max(set(xs), key=lambda v: (xs.count(v), -v))

def spread(xs):
    return max(xs) - min(xs)

def variance(xs):
    m = mean(xs)
    return sum((x - m) ** 2 for x in xs) / len(xs)

def stdev(xs):
    return variance(xs) ** 0.5

def clamp(x, lo, hi):
    return max(lo, min(hi, x))
