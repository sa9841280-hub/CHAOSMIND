"""Generic equal-budget discovery + evidence integration for a fixture."""
import os, sys, time, json, importlib.util, ast, random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, ROOT)

from chaosmind.evidence_v2 import (
    StaticCollector, DynamicCollector, SBFLCollector, fuse, AuditTrail, should_abstain,
)

BUDGET = 150  # executions per strategy per fixture

def load_spec(fixture):
    spec_path = os.path.join(HERE, "fixtures", fixture, "spec.py")
    spec = importlib.util.spec_from_file_location(f"spec_{fixture}", spec_path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def ast_static_edges(fixture, test_names, COMPONENTS):
    """Parse tests.py AST to get static edges for original tests."""
    tests_path = os.path.join(HERE, "fixtures", fixture, "target", "tests.py")
    with open(tests_path) as fh:
        tree = ast.parse(fh.read())
    name_to_comp = {}
    for c in COMPONENTS:
        name_to_comp[c.split("::")[1]] = c
    edges = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            comps = set()
            for sub in ast.walk(node):
                if isinstance(sub, ast.Call):
                    fn = None
                    if isinstance(sub.func, ast.Name):
                        fn = sub.func.id
                    elif isinstance(sub.func, ast.Attribute):
                        fn = sub.func.attr
                    if fn in name_to_comp:
                        comps.add(name_to_comp[fn])
            edges[node.name] = comps
    # ensure all test_names present
    for tn in test_names:
        edges.setdefault(tn, set())
    return edges

def run_strategy(spec, strategy):
    cands = spec.gen_candidates(strategy)
    random.seed(99)
    random.shuffle(cands)
    cands = cands[:BUDGET]
    cases = []
    t0 = time.time()
    seen = set()
    for comp, args in cands:
        key = (comp, repr(args))
        if key in seen:
            continue
        seen.add(key)
        status, detail, executed = spec.run_one(comp, args)
        if status == "fail":
            safe_args = []
            for a in args:
                if callable(a):
                    safe_args.append(repr(a))
                elif isinstance(a, (list, tuple)):
                    safe_args.append([repr(x) if callable(x) else x for x in a])
                else:
                    safe_args.append(a)
            cases.append({
                "strategy": strategy,
                "component": comp,
                "args": safe_args,
                "detail": detail,
                "executed": sorted(executed),
            })
    elapsed = time.time() - t0
    return cases, elapsed, len(cands)

def run_fixture(fixture):
    spec = load_spec(fixture)
    COMPONENTS = spec.COMPONENTS
    OUT = os.path.join(HERE, "out", fixture)
    os.makedirs(OUT, exist_ok=True)

    results = {}
    selected_cases = []
    for strat in ["random", "boundary", "selected"]:
        cases, elapsed, ngen = run_strategy(spec, strat)
        results[strat] = {
            "generated": ngen,
            "failures": len(cases),
            "elapsed_seconds": round(elapsed, 4),
            "distinct_components_failed": sorted(set(c["component"] for c in cases)),
            "cases": cases,
        }
        if strat == "selected":
            selected_cases = cases

    cases2, _, _ = run_strategy(spec, "selected")
    reproducible = (len(cases2) == len(selected_cases))

    mod = spec.load_tests()
    test_names = [n for n in dir(mod) if n.startswith("test_")]

    def run_test_trace(tf):
        executed = set(); failed = False
        def tr(frame, event, arg):
            if event == "call":
                name = frame.f_code.co_name
                fname = os.path.basename(frame.f_code.co_filename).replace(".py", "")
                for stem in set(c.split("::")[0] for c in COMPONENTS):
                    if fname == stem and f"{stem}::{name}" in COMPONENTS:
                        executed.add(f"{stem}::{name}")
            return tr
        old = sys.gettrace(); sys.settrace(tr)
        try:
            tf()
        except Exception:
            failed = True
        sys.settrace(old)
        return executed, failed

    coverage = {}
    outcomes = {}
    for tn in test_names:
        ex, fl = run_test_trace(getattr(mod, tn))
        coverage[tn] = ex
        outcomes[tn] = "fail" if fl else "pass"

    combined_outcomes = dict(outcomes)
    combined_coverage = {k: set(v) for k, v in coverage.items()}
    for i, c in enumerate(selected_cases):
        tname = f"gen_{i}"
        combined_outcomes[tname] = "fail"
        combined_coverage[tname] = set(c["executed"])

    # static edges: AST for original tests; generated tests have none
    orig_static = ast_static_edges(fixture, test_names, COMPONENTS)
    static_edges = {}
    for t in combined_outcomes:
        if t in orig_static:
            static_edges[t] = set(orig_static[t])
        else:
            static_edges[t] = set()

    failed_tests = set(t for t, o in combined_outcomes.items() if o == "fail")
    all_tests = set(combined_outcomes.keys())
    component_tests = {}
    for comp in COMPONENTS:
        component_tests[comp] = set(t for t in combined_outcomes if comp in combined_coverage.get(t, set()))

    static_records = StaticCollector().collect(static_edges)
    dynamic_records = DynamicCollector().collect({k: sorted(v) for k, v in combined_coverage.items()})
    sbfl_records = SBFLCollector().collect(failed_tests, all_tests, component_tests)
    all_records = static_records + dynamic_records + sbfl_records
    states = fuse(all_records)
    at = AuditTrail(); at.add_records(all_records); at.set_states(states)

    sbfl_scores = {}
    for comp in COMPONENTS:
        recs = [r for r in sbfl_records if r.target == comp]
        sbfl_scores[comp] = recs[0].suspiciousness if recs else 0.0

    combined_ranking = sorted(COMPONENTS, key=lambda c: -sbfl_scores.get(c, 0))

    # abstained components
    abstained = sorted(set(c for (t, c), info in states.items()
                          if should_abstain(info["state"])))

    results["evidence_after_discovery"] = {
        "test_outcomes": combined_outcomes,
        "sbfl_scores": sbfl_scores,
        "combined_ranking": combined_ranking,
        "abstained_components": abstained,
        "contradiction_count": at.summary().get("conflict_count", 0),
        "audit_summary": at.summary(),
    }
    results["reproducibility_selected"] = reproducible

    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results, spec

def main():
    all_results = {}
    for fx in ["numerical", "dataproc", "stateflow"]:
        print(f"\n=== {fx} ===")
        res, spec = run_fixture(fx)
        for strat in ["random", "boundary", "selected"]:
            r = res[strat]
            print(f"  {strat}: gen={r['generated']} fail={r['failures']} "
                  f"comps={r['distinct_components_failed']} time={r['elapsed_seconds']}")
        print(f"  reproducible: {res['reproducibility_selected']}")
        print(f"  ranking: {res['evidence_after_discovery']['combined_ranking']}")
        print(f"  abstained: {res['evidence_after_discovery']['abstained_components']}")
        print(f"  contradictions: {res['evidence_after_discovery']['contradiction_count']}")
        all_results[fx] = res
    with open(os.path.join(HERE, "out", "all_results.json"), "w") as f:
        json.dump(all_results, f, indent=2)
    print("\nAll results written to out/all_results.json")

if __name__ == "__main__":
    main()
