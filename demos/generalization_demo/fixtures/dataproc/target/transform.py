"""Transforms. Defects: filter_nulls keeps empty strings; group_by crashes on missing; top_n off by one."""

def filter_nulls(records):
    # DEFECT: keeps empty strings (should drop them)
    out = []
    for r in records:
        if r is not None:
            out.append(r)
    return out

def map_field(records, field, fn):
    out = []
    for r in records:
        nr = dict(r)
        nr[field] = fn(r.get(field))
        out.append(nr)
    return out

def group_by(records, key):
    # DEFECT: crashes on missing key (KeyError)
    groups = {}
    for r in records:
        k = r[key]
        groups.setdefault(k, []).append(r)
    return groups

def flatten(nested):
    out = []
    for item in nested:
        if isinstance(item, list):
            out.extend(flatten(item))
        else:
            out.append(item)
    return out
