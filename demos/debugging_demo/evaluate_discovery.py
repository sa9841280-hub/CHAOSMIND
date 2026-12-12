"""Blind evaluation of test discovery results."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "ground_truth", "defects.json")) as f:
    gt = json.load(f)
defect_comps = set(f"{d['file'].replace('.py','')}::{d['function']}" for d in gt["defects"])

with open(os.path.join(HERE, "out", "discovery_results.json")) as f:
    res = json.load(f)

print("Defect components:", sorted(defect_comps))
print()
for strat in ["random", "boundary", "selected"]:
    r = res[strat]
    failed_comps = set(r["distinct_components_failed"])
    exposed = failed_comps & defect_comps
    falsepos = failed_comps - defect_comps
    print(f"== {strat} ==")
    print(f"  generated: {r['generated']}")
    print(f"  failures: {r['failures']}")
    print(f"  defects exposed: {sorted(exposed)} ({len(exposed)}/{len(defect_comps)})")
    print(f"  false-positive components: {sorted(falsepos)}")
    print(f"  time: {r['elapsed_seconds']}s")
    print()

print("Reproducible (selected):", res["reproducibility_selected"])
print()
ev = res["evidence_after_discovery"]
print("After discovery SBFL top-5:", ev["combined_ranking"][:5])
print("D1 (calc::divide) SBFL:", ev["sbfl_scores"].get("calc::divide"))
print("Failures in combined suite:", sum(1 for o in ev["test_outcomes"].values() if o=="fail"))

# false positives count in selected cases
sel_cases = res["selected"]["cases"]
fp_cases = [c for c in sel_cases if c["component"] not in defect_comps]
print("Selected failure cases on non-defect components:", len(fp_cases))
print("  components:", sorted(set(c["component"] for c in fp_cases)))

with open(os.path.join(HERE, "out", "discovery_evaluation.json"), "w") as f:
    json.dump({
        "defects": sorted(defect_comps),
        "strategies": {s: {
            "generated": res[s]["generated"],
            "failures": res[s]["failures"],
            "defects_exposed": sorted(set(res[s]["distinct_components_failed"]) & defect_comps),
            "false_positive_components": sorted(set(res[s]["distinct_components_failed"]) - defect_comps),
            "time": res[s]["elapsed_seconds"],
        } for s in ["random","boundary","selected"]},
        "reproducible": res["reproducibility_selected"],
        "d1_sbfl_after": ev["sbfl_scores"].get("calc::divide"),
        "fp_cases_selected": len(fp_cases),
    }, f, indent=2)
