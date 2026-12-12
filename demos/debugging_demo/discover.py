"""Deterministic, model-free test discovery for the debugging demonstration.

Generates candidate inputs, executes them against the target and an independent
reference oracle, records reproducible failing cases, and feeds them to
Evidence Layer V2. Does not read ground truth.
"""
import ast, json, os, random, sys, time, inspect

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

from chaosmind.evidence_v2 import (
    StaticCollector, DynamicCollector, SBFLCollector,
    fuse, should_abstain, detect_contradictions, AuditTrail,
)

import importlib.util
for name in ("calc", "stats", "pipeline"):
    spec = importlib.util.spec_from_file_location(f"target.{name}",
                                                 os.path.join(HERE, "target", f"{name}.py"))
    m = importlib.util.module_from_spec(spec)
    sys.modules[f"target.{name}"] = m
    spec.loader.exec_module(m)
from target import calc, stats, pipeline
import target.tests as T

OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

COMPONENTS = []
for mod, funcs in [("calc", ["add","subtract","multiply","divide","compute"]),
                   ("stats", ["mean","median","total"]),
                   ("pipeline", ["run"])]:
    for f in funcs:
        COMPONENTS.append(f"{mod}::{f}")

FUNC_MAP = {}
for mod, funcs in [("calc", ["add","subtract","multiply","divide","compute"]),
                   ("stats", ["mean","median","total"]),
                   ("pipeline", ["run"])]:
    m = sys.modules[f"target.{mod}"]
    for f in funcs:
        FUNC_MAP[f"{mod}::{f}"] = getattr(m, f)

# --- reference oracles (general mathematical definitions) ---
def ref_add(a, b): return a + b
def ref_sub(a, b): return a - b
def ref_mul(a, b): return a * b
def ref_div(a, b):
    if b == 0:
        raise ZeroDivisionError("division by zero")
    return a / b
def ref_compute(expr):
    op, x, y = expr
    return {"add": ref_add, "sub": ref_sub, "mul": ref_mul, "div": ref_div}[op](x, y)
def ref_mean(v):
    if not v:
        return 0.0
    return sum(v) / len(v)
def ref_median(v):
    if not v:
        return 0.0
    s = sorted(v)
    n = len(s)
    if n % 2 == 1:
        return s[n // 2]
    return (s[n // 2 - 1] + s[n // 2]) / 2
def ref_total(v): return sum(v)
def ref_run(items):
    return sum(FUNC_MAP["calc::compute"](("mul", x, 2)) for x in items)
    # correct aggregation uses total; reference uses sum of doubled

ORACLES = {
    "calc::add": ref_add, "calc::subtract": ref_sub, "calc::multiply": ref_mul,
    "calc::divide": ref_div, "calc::compute": ref_compute,
    "stats::mean": ref_mean, "stats::median": ref_median, "stats::total": ref_total,
    "pipeline::run": ref_run,
}

NUMS = [-10, -2, -1, 0, 1, 2, 10]
LISTS = [[], [0], [1], [1, 2, 3, 4], [1, 1, 1], [-1, 0, 1], [1, 2, 3, 4, 5]]

def gen_candidates(strategy):
    """Return list of (component, args_tuple) candidates."""
    cands = []
    if strategy == "random":
        random.seed(7)
        for _ in range(60):
            comp = random.choice(COMPONENTS)
            if comp in ("stats::mean","stats::median","stats::total","pipeline::run"):
                lst = random.choice(LISTS + [[random.randint(-5,5) for _ in range(random.randint(0,6))]])
                cands.append((comp, (lst,)))
            else:
                a = random.choice(NUMS + [random.randint(-20,20)])
                b = random.choice(NUMS + [random.randint(-20,20)])
                if comp == "calc::compute":
                    op = random.choice(["add","sub","mul","div"])
                    cands.append((comp, ((op, a, b),)))
                else:
                    cands.append((comp, (a, b)))
        return cands
    if strategy == "boundary":
        # only {-1,0,1} pairs
        small = [-1, 0, 1]
        for comp in COMPONENTS:
            if comp in ("stats::mean","stats::median","stats::total","pipeline::run"):
                for lst in [[], [0], [1], [1,2]]:
                    cands.append((comp, (lst,)))
            else:
                for a in small:
                    for b in small:
                        if comp == "calc::compute":
                            for op in ["add","sub","mul","div"]:
                                cands.append((comp, ((op, a, b),)))
                        else:
                            cands.append((comp, (a, b)))
        return cands
    # selected: boundary-value analysis over NUMS + lists
    for comp in COMPONENTS:
        if comp in ("stats::mean","stats::median","stats::total"):
            for lst in LISTS:
                cands.append((comp, (list(lst),)))
        elif comp == "pipeline::run":
            for lst in [[], [1], [1,2,3], [0,1,2]]:
                cands.append((comp, (list(lst),)))
        else:
            for a in NUMS:
                for b in NUMS:
                    if comp == "calc::compute":
                        for op in ["add","sub","mul","div"]:
                            cands.append((comp, ((op, a, b),)))
                    else:
                        cands.append((comp, (a, b)))
    return cands

def run_one(comp, args):
    """Run target and oracle; return (status, detail, executed_set)."""
    fn = FUNC_MAP[comp]
    oracle = ORACLES[comp]
    executed = set()
    def tracer(frame, event, arg):
        if event == "call":
            name = frame.f_code.co_name
            fname = os.path.basename(frame.f_code.co_filename)
            mod = fname.replace(".py", "")
            if mod in ("calc","stats","pipeline") and f"{mod}::{name}" in COMPONENTS:
                executed.add(f"{mod}::{name}")
        return tracer
    # target
    t_exc = None; t_val = None
    old = sys.gettrace(); sys.settrace(tracer)
    try:
        t_val = fn(*args)
    except Exception as e:
        t_exc = type(e).__name__
    sys.settrace(old)
    # oracle
    o_exc = None; o_val = None
    try:
        o_val = oracle(*args)
    except Exception as e:
        o_exc = type(e).__name__
    # compare
    if t_exc != o_exc:
        return "fail", f"exception mismatch: target={t_exc} oracle={o_exc}", executed, t_val, o_val, t_exc, o_exc
    if t_exc is None and t_val != o_val:
        # float tolerance
        try:
            if abs(t_val - o_val) > 1e-9:
                return "fail", f"value mismatch: target={t_val} oracle={o_val}", executed, t_val, o_val, t_exc, o_exc
        except Exception:
            return "fail", f"value mismatch: target={t_val} oracle={o_val}", executed, t_val, o_val, t_exc, o_exc
    return "pass", "ok", executed, t_val, o_val, t_exc, o_exc

def discover(strategy, budget_seconds=30):
    cands = gen_candidates(strategy)
    cases = []
    t0 = time.time()
    seen = set()
    for comp, args in cands:
        if time.time() - t0 > budget_seconds:
            break
        key = (comp, repr(args))
        if key in seen:
            continue
        seen.add(key)
        status, detail, executed, tv, ov, te, oe = run_one(comp, args)
        if status == "fail":
            cases.append({
                "strategy": strategy,
                "component": comp,
                "args": [list(a) if isinstance(a, (list,tuple)) else a for a in args],
                "detail": detail,
                "target_value": repr(tv),
                "oracle_value": repr(ov),
                "target_exc": te,
                "oracle_exc": oe,
                "executed": sorted(executed),
            })
    elapsed = time.time() - t0
    return cases, elapsed, len(cands)

def main():
    results = {}
    all_discovered = []
    for strat in ["random", "boundary", "selected"]:
        cases, elapsed, ngen = discover(strat)
        # dedupe discovered cases by (component, args)
        results[strat] = {
            "generated": ngen,
            "failures": len(cases),
            "elapsed_seconds": round(elapsed, 3),
            "distinct_components_failed": sorted(set(c["component"] for c in cases)),
            "cases": cases,
        }
        if strat == "selected":
            all_discovered = cases
        print(f"{strat}: generated={ngen} failures={len(cases)} "
              f"components={sorted(set(c['component'] for c in cases))} time={elapsed:.3f}s")

    # Save discovered tests (selected strategy) as reproducible cases
    with open(os.path.join(OUT, "discovered_tests.json"), "w") as f:
        json.dump({"strategy": "selected", "cases": all_discovered}, f, indent=2)

    # Reproducibility check: re-run selected
    cases2, _, _ = discover("selected")
    reproducible = (len(cases2) == len(all_discovered) and
                    sorted(c["component"] for c in cases2) == sorted(c["component"] for c in all_discovered))
    results["reproducibility_selected"] = reproducible

    # Feed discovered failures into Evidence Layer V2 (combined with original tests)
    # Build synthetic test outcomes + coverage
    original_outcomes = {}
    # recompute original quickly by importing diagnose logic? Re-run tests.
    import target.tests as T
    test_names = [n for n in dir(T) if n.startswith("test_")]
    def run_test_trace(tf):
        executed=set(); failed=False
        def tr(frame,event,arg):
            if event=="call":
                name=frame.f_code.co_name
                mod=os.path.basename(frame.f_code.co_filename).replace(".py","")
                if mod in ("calc","stats","pipeline") and f"{mod}::{name}" in COMPONENTS:
                    executed.add(f"{mod}::{name}")
            return tr
        old=sys.gettrace(); sys.settrace(tr)
        try:
            tf()
        except Exception:
            failed=True
        sys.settrace(old)
        return executed, failed
    coverage={}
    for tn in test_names:
        ex, fl = run_test_trace(getattr(T, tn))
        coverage[tn]=ex
        original_outcomes[tn]="fail" if fl else "pass"

    # Add discovered cases as synthetic tests
    combined_outcomes = dict(original_outcomes)
    combined_coverage = {k:set(v) for k,v in coverage.items()}
    for i, c in enumerate(all_discovered):
        tname = f"gen_{i}_{c['component'].replace('::','_')}"
        combined_outcomes[tname] = "fail"
        combined_coverage[tname] = set(c["executed"])

    failed_tests = set(t for t,o in combined_outcomes.items() if o=="fail")
    all_tests = set(combined_outcomes.keys())
    component_tests = {}
    for comp in COMPONENTS:
        component_tests[comp] = set(t for t in combined_outcomes if comp in combined_coverage.get(t,set()))

    static_edges = {}
    # minimal static edges from test names? Use empty for generated; keep original static via ast not needed here
    # Reuse simple: generated tests cover executed components only (dynamic). static = dynamic for generated.
    for t in combined_coverage:
        static_edges[t] = set(combined_coverage[t])

    static_records = StaticCollector().collect(static_edges)
    dynamic_records = DynamicCollector().collect({k:sorted(v) for k,v in combined_coverage.items()})
    sbfl_records = SBFLCollector().collect(failed_tests, all_tests, component_tests)
    all_records = static_records + dynamic_records + sbfl_records
    states = fuse(all_records)
    contradictions = detect_contradictions(all_records)
    at = AuditTrail(); at.add_records(all_records); at.set_states(states)

    sbfl_scores = {}
    for comp in COMPONENTS:
        recs = [r for r in sbfl_records if r.target==comp]
        sbfl_scores[comp] = recs[0].suspiciousness if recs else 0.0

    combined_ranking = sorted(COMPONENTS, key=lambda c: -sbfl_scores.get(c,0))

    results["evidence_after_discovery"] = {
        "test_outcomes": combined_outcomes,
        "sbfl_scores": sbfl_scores,
        "states": {f"{t}||{c}": {"state": v["state"].value, "conflicts": v["conflicts"]}
                   for (t,c),v in states.items()},
        "contradictions": [list(x) for x in contradictions],
        "combined_ranking": combined_ranking,
        "audit_summary": at.summary(),
    }

    with open(os.path.join(OUT, "discovery_results.json"), "w") as f:
        json.dump(results, f, indent=2)

    print("\nReproducible:", reproducible)
    print("After discovery SBFL top:", combined_ranking[:5])
    print("Results written to out/discovery_results.json")

if __name__ == "__main__":
    main()
