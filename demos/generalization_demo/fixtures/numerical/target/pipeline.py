"""Numerical pipeline."""

from .mathops import clamp, normalize, safe_sqrt


def run_pipeline(values):
    c = [clamp(v, 0, 10) for v in values]
    n = normalize(c)
    return [safe_sqrt(v) for v in n]
