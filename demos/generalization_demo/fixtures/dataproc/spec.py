import os, sys, random

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import importlib.util
for name in ("transform", "aggregate", "pipeline"):
    spec = importlib.util.spec_from_file_location(f"target.{name}",
                                                 os.path.join(HERE, "target", f"{name}.py"))
    m = importlib.util.module_from_spec(spec)
    sys.modules[f"target.{name}"] = m
    spec.loader.exec_module(m)
from target import transform, aggregate, pipeline

COMPONENTS = ["transform::filter_nulls", "transform::map_field", "transform::group_by",
              "transform::flatten", "aggregate::count_by", "aggregate::top_n",
              "pipeline::process"]

FUNC_MAP = {
    "transform::filter_nulls": transform.filter_nulls,
    "transform::map_field": transform.map_field,
    "transform::group_by": transform.group_by,
    "transform::flatten": transform.flatten,
    "aggregate::count_by": aggregate.count_by,
    "aggregate::top_n": aggregate.top_n,
    "pipeline::process": pipeline.process,
}

def ref_filter_nulls(records):
    out = []
    for r in records:
        if r is not None and r != "":
            out.append(r)
    return out
def ref_map_field(records, field, fn):
    out = []
    for r in records:
        nr = dict(r); nr[field] = fn(r.get(field)); out.append(nr)
    return out
def ref_group_by(records, key):
    groups = {}
    for r in records:
        k = r.get(key) if isinstance(r, dict) else None
        # reference: skip records missing key? Keep simple: use get with None bucket
        groups.setdefault(k, []).append(r)
    return groups
def ref_flatten(nested):
    out = []
    for item in nested:
        if isinstance(item, list):
            out.extend(ref_flatten(item))
        else:
            out.append(item)
    return out
def ref_count_by(records, field):
    from collections import Counter
    return dict(Counter(r.get(field) for r in records))
def ref_top_n(items, n):
    s = sorted(items, reverse=True)
    return s[:n]
def ref_process(records, key, n):
    filtered = ref_filter_nulls(records)
    grouped = ref_group_by(filtered, key)
    sizes = [len(v) for v in grouped.values()]
    return ref_top_n(sizes, n)

ORACLES = {
    "transform::filter_nulls": ref_filter_nulls,
    "transform::map_field": ref_map_field,
    "transform::group_by": ref_group_by,
    "transform::flatten": ref_flatten,
    "aggregate::count_by": ref_count_by,
    "aggregate::top_n": ref_top_n,
    "pipeline::process": ref_process,
}

RECORDS = [{"k": "a", "v": 1}, {"k": "b", "v": 2}, {"k": "a", "v": 3}]
NESTED = [[1, 2], [3, [4, 5]], 6]

def gen_candidates(strategy):
    cands = []
    if strategy == "random":
        import random
        random.seed(21)
        for _ in range(2000):
            comp = random.choice(COMPONENTS)
            if comp == "transform::filter_nulls":
                cands.append((comp, ([None, {"a": 1}, "", {"b": 2}],)))
            elif comp == "transform::map_field":
                cands.append((comp, ([{"x": 1}, {"x": 2}], "x", lambda v: v + 1)))
            elif comp == "transform::group_by":
                cands.append((comp, ([{"k": "a"}, {"k": "b"}], "k")))
            elif comp == "transform::flatten":
                cands.append((comp, (NESTED,)))
            elif comp == "aggregate::count_by":
                cands.append((comp, ([{"k": "a"}, {"k": "a"}, {"k": "b"}], "k")))
            elif comp == "aggregate::top_n":
                cands.append((comp, ([random.randint(0, 9) for _ in range(5)], random.choice([0, 1, 2, 3]))))
            else:
                cands.append((comp, ([{"k": "a"}, {"k": "b"}], "k", 1)))
        return cands
    if strategy == "boundary":
        for comp in COMPONENTS:
            if comp == "transform::filter_nulls":
                cands.append((comp, ([None, "", {"a": 1}],)))
                cands.append((comp, ([],)))
            elif comp == "transform::group_by":
                cands.append((comp, ([{"k": "a"}, {"missing": 1}], "k")))
                cands.append((comp, ([], "k")))
            elif comp == "aggregate::top_n":
                for n in [0, 1, 2]:
                    cands.append((comp, ([5, 1, 3], n)))
            elif comp == "transform::flatten":
                cands.append((comp, ([[], [1], [[2]]],)))
            else:
                cands.append((comp, (RECORDS, "k", 1)))
        return cands
    # selected
    for comp in COMPONENTS:
        if comp == "transform::filter_nulls":
            cands.append((comp, ([None, "", {"a": 1}, {"b": 2}],)))
            cands.append((comp, ([],)))
            cands.append((comp, (["", None],)))
        elif comp == "transform::map_field":
            cands.append((comp, ([{"x": 1}, {"x": 2}], "x", lambda v: v * 2)))
            cands.append((comp, ([], "x", lambda v: v)))
        elif comp == "transform::group_by":
            cands.append((comp, ([{"k": "a"}, {"k": "b"}, {"k": "a"}], "k")))
            cands.append((comp, ([{"other": 1}], "k")))
            cands.append((comp, ([], "k")))
        elif comp == "transform::flatten":
            cands.append((comp, ([[], [1, [2, [3]]]],)))
            cands.append((comp, ([],)))
        elif comp == "aggregate::count_by":
            cands.append((comp, ([{"k": "a"}, {"k": "a"}, {"k": "b"}], "k")))
            cands.append((comp, ([], "k")))
        elif comp == "aggregate::top_n":
            for n in [0, 1, 2, 3]:
                cands.append((comp, ([5, 1, 3, 2, 4], n)))
            cands.append((comp, ([], 1)))
        else:
            cands.append((comp, (RECORDS, "k", 1)))
            cands.append((comp, ([], "k", 1)))
    return cands

def run_one(comp, args):
    fn = FUNC_MAP[comp]; oracle = ORACLES[comp]
    executed = set()
    def tracer(frame, event, arg):
        if event == "call":
            name = frame.f_code.co_name
            mod = os.path.basename(frame.f_code.co_filename).replace(".py", "")
            for prefix in ("transform", "aggregate", "pipeline"):
                if mod == prefix and f"{prefix}::{name}" in COMPONENTS:
                    executed.add(f"{prefix}::{name}")
        return tracer
    t_exc = None; t_val = None
    old = sys.gettrace(); sys.settrace(tracer)
    try:
        t_val = fn(*args)
    except Exception as e:
        t_exc = type(e).__name__
    sys.settrace(old)
    o_exc = None; o_val = None
    try:
        o_val = oracle(*args)
    except Exception as e:
        o_exc = type(e).__name__
    if t_exc != o_exc:
        return "fail", f"exc mismatch: target={t_exc} oracle={o_exc}", executed
    if t_exc is None:
        try:
            if t_val != o_val:
                return "fail", f"val mismatch: target={t_val} oracle={o_val}", executed
        except Exception:
            return "fail", f"val mismatch: target={t_val} oracle={o_val}", executed
    return "pass", "ok", executed

def load_tests():
    import importlib.util
    spec = importlib.util.spec_from_file_location("target.tests", os.path.join(HERE, "target", "tests.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
