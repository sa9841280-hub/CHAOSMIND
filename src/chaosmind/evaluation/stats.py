"""Small-sample statistics: bootstrap confidence intervals and paired tests.

Method, stated once and used everywhere:

* The unit of replication is the **task**, not the individual run. Several
  seeds of the same task are averaged first. Tasks written by one author are
  not independent draws from the world, but they are the independent unit we
  have, and pooling seeds would understate the uncertainty.
* Confidence intervals are **percentile bootstrap** intervals over tasks, with
  ``10_000`` resamples and a fixed seed, so the interval is itself reproducible.
* Comparisons are **paired** by task: the difference between two policies is
  computed per task, then bootstrapped. Comparing unpaired means would ignore
  that both policies saw the same task.
* A difference whose 95% interval contains zero is reported as inconclusive,
  not as a win. An advantage is only called real if the interval excludes zero
  *and* the effect is larger than the spread across tasks.
"""

from __future__ import annotations

import math
import random
from typing import Sequence

DEFAULT_RESAMPLES = 10_000
DEFAULT_ALPHA = 0.05


def mean(values: Sequence[float]) -> float:
    if not values:
        raise ValueError("mean of an empty sequence")
    return math.fsum(values) / len(values)


def stdev(values: Sequence[float]) -> float:
    if len(values) < 2:
        return 0.0
    centre = mean(values)
    variance = math.fsum((value - centre) ** 2 for value in values) / (len(values) - 1)
    return math.sqrt(max(0.0, variance))


def bootstrap_ci(
    values: Sequence[float],
    resamples: int = DEFAULT_RESAMPLES,
    alpha: float = DEFAULT_ALPHA,
    seed: int = 20260101,
) -> tuple[float, float, float]:
    """Return (mean, lower, upper) for the mean of ``values``."""
    if not values:
        return (float("nan"), float("nan"), float("nan"))
    point = mean(values)
    if len(values) == 1:
        return (point, point, point)
    rng = random.Random(seed)
    n = len(values)
    estimates = []
    for _ in range(resamples):
        total = 0.0
        for _ in range(n):
            total += values[rng.randrange(n)]
        estimates.append(total / n)
    estimates.sort()
    lower = estimates[int((alpha / 2.0) * resamples)]
    upper = estimates[min(resamples - 1, int((1.0 - alpha / 2.0) * resamples))]
    return (point, lower, upper)


def paired_bootstrap_diff(
    a: Sequence[float],
    b: Sequence[float],
    resamples: int = DEFAULT_RESAMPLES,
    alpha: float = DEFAULT_ALPHA,
    seed: int = 20260101,
) -> dict[str, float]:
    """Bootstrap the mean of a - b, paired element by element.

    Both sequences must be aligned on the same tasks.
    """
    if len(a) != len(b):
        raise ValueError("paired_bootstrap_diff: sequences must have equal length")
    if not a:
        raise ValueError("paired_bootstrap_diff: empty input")
    diffs = [x - y for x, y in zip(a, b)]
    point, lower, upper = bootstrap_ci(diffs, resamples=resamples, alpha=alpha, seed=seed)
    wins = sum(1 for value in diffs if value > 0.0)
    losses = sum(1 for value in diffs if value < 0.0)
    ties = len(diffs) - wins - losses
    return {
        "mean_diff": point,
        "ci_lower": lower,
        "ci_upper": upper,
        "n_tasks": float(len(diffs)),
        "wins": float(wins),
        "losses": float(losses),
        "ties": float(ties),
        "win_rate": wins / len(diffs),
        "excludes_zero": float(lower > 0.0 or upper < 0.0),
    }


def holm_adjust(p_values: Sequence[float]) -> list[float]:
    """Holm-Bonferroni step-down adjustment.

    Kept for completeness. The benchmark reports raw intervals and states the
    number of comparisons; no p-values are computed for the main table, so this
    function is not used there.
    """
    m = len(p_values)
    order = sorted(range(m), key=lambda i: p_values[i])
    adjusted = [0.0] * m
    running = 0.0
    for rank, index in enumerate(order):
        value = min(1.0, (m - rank) * p_values[index])
        running = max(running, value)
        adjusted[index] = running
    return adjusted


def summarise(values: Sequence[float]) -> dict[str, float]:
    point, lower, upper = bootstrap_ci(values)
    return {
        "n": len(values),
        "mean": point,
        "ci_lower": lower,
        "ci_upper": upper,
        "stdev": stdev(values),
        "min": min(values) if values else float("nan"),
        "max": max(values) if values else float("nan"),
    }
