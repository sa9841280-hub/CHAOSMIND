"""Pipeline. Contains defect D3 in run (uses mean instead of total)."""

from .calc import compute
from .stats import mean, total


def run(items):
    # DEFECT D3: should aggregate with total, uses mean instead
    results = [compute(("mul", x, 2)) for x in items]
    return mean(results)
