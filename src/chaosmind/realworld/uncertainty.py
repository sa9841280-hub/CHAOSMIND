"""Uncertainty-aware diagnostics (Phase 2.6).

Adds an explicit 'unknown' handling, a confidence measure, and an abstention rule
on top of the existing fixed likelihood model. The base model is not changed.
"""

from __future__ import annotations

import math
from typing import Dict, List

ABSTAIN_THRESHOLD = 0.30
MIN_SELECTED = 2


def reference_completeness(task) -> float:
    """Fraction of tests that have at least one candidate class (likelihood > eps)."""
    eps = 0.05
    n = len(task.tests)
    if n == 0:
        return 0.0
    ok = 0
    for ti in range(n):
        if any(task.likelihood[h][ti] > eps + 1e-9 for h in range(len(task.hypotheses))):
            ok += 1
    return ok / n


def posterior_entropy(posterior: List[float]) -> float:
    h = 0.0
    for p in posterior:
        if p > 0:
            h -= p * math.log(p)
    return h


def confidence(posterior: List[float]) -> float:
    return max(posterior) if posterior else 0.0


def should_abstain(posterior: List[float], n_selected: int) -> bool:
    if n_selected < MIN_SELECTED:
        return True
    if confidence(posterior) < ABSTAIN_THRESHOLD:
        return True
    return False


def robust_likelihood(task, ti: int) -> List[float]:
    """If a test has no candidate above epsilon, treat as uninformative (all eps)."""
    eps = 0.05
    row = [task.likelihood[h][ti] for h in range(len(task.hypotheses))]
    if not any(v > eps + 1e-9 for v in row):
        return [eps for _ in row]
    return row
