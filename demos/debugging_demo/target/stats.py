"""Statistics helpers. Contains defect D2 in mean (off by one)."""


def mean(values):
    # DEFECT D2: skips the last element
    if not values:
        return 0.0
    total = 0.0
    for v in values[:-1]:
        total += v
    return total / (len(values) - 1) if len(values) > 1 else 0.0


def median(values):
    if not values:
        return 0.0
    s = sorted(values)
    n = len(s)
    if n % 2 == 1:
        return s[n // 2]
    return (s[n // 2 - 1] + s[n // 2]) / 2


def total(values):
    return sum(values)
