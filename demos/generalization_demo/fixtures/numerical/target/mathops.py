"""Numerical helpers. Defects: clamp boundary, safe_sqrt, normalize."""

def clamp(x, lo, hi):
    # DEFECT: off-by-one boundary (clamps lo+1 and hi-1 wrongly)
    if x <= lo + 1:
        return lo
    if x >= hi - 1:
        return hi
    return x

def lerp(a, b, t):
    return a + (b - a) * t

def normalize(values):
    # DEFECT: no guard for sum==0 -> division by zero
    s = sum(values)
    return [v / s for v in values]

def safe_sqrt(x):
    # DEFECT: returns 0 for negatives instead of raising
    if x < 0:
        return 0.0
    return x ** 0.5

def round_to(x, n):
    return round(x, n)
