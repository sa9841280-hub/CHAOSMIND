"""Pipeline."""

from .transform import filter_nulls, group_by
from .aggregate import top_n


def process(records, key, n):
    filtered = filter_nulls(records)
    grouped = group_by(filtered, key)
    sizes = [len(v) for v in grouped.values()]
    return top_n(sizes, n)
