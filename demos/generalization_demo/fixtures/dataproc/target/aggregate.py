"""Aggregates. Defect: top_n returns n+1."""

def count_by(records, field):
    from collections import Counter
    return dict(Counter(r.get(field) for r in records))

def top_n(items, n):
    # DEFECT: returns n+1 items
    s = sorted(items, reverse=True)
    return s[:n+1]
