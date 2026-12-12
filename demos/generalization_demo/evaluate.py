"""Blind evaluation of generalization discovery results."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = ["numerical", "dataproc", "stateflow"]

def load_gt(fx):
    with open(os.path.join(HERE, "fixtures", fx, "ground_truth", "defects.json")) as f:
        gt = json.load(f)
    return set(f"{d['file'].replace('.py','')}::{d['function']}" for d in gt["defects"])

all_summary = {}
for fx in FIXTURES:
    defects = load_gt(fx)
    with open(os.path.join(HERE, "out", fx, "results.json")) as f:
        res = json.load(f)
    print(f"\n=== {fx} ===")
    print("Hidden defects:", sorted(defects))
    for strat in ["random", "boundary", "selected"]:
        r = res[strat]
        failed_comps = set(r["distinct_components_failed"])
        exposed = failed_comps & defects
        fp = failed_comps - defects
        print(f"  {strat}: gen={r['generated']} fail={r['failures']} "
              f"defects_exposed={len(exposed)}/{len(defects)} {sorted(exposed)} "
              f"fp_components={sorted(fp)} time={r['elapsed_seconds']}s")
    # evidence ranking
    ev = res["evidence_after_discovery"]
    ranking = ev["combined_ranking"]
    top3_defects = [c for c in ranking[:3] if c in defects]
    print(f"  evidence ranking top5: {ranking[:5]}")
    print(f"  defects in top3: {top3_defects}")
    print(f"  abstained: {ev.get('abstained_components')}")
    print(f"  contradictions: {ev.get('contradiction_count')}")
    print(f"  reproducible: {res['reproducibility_selected']}")
    all_summary[fx] = {
        "defects": sorted(defects),
        "strategies": {s: {
            "generated": res[s]["generated"],
            "failures": res[s]["failures"],
            "defects_exposed": sorted(set(res[s]["distinct_components_failed"]) & defects),
            "fp_components": sorted(set(res[s]["distinct_components_failed"]) - defects),
            "time": res[s]["elapsed_seconds"],
        } for s in ["random", "boundary", "selected"]},
        "evidence_top5": ranking[:5],
        "defects_in_top3": [c for c in ranking[:3] if c in defects],
        "reproducible": res["reproducibility_selected"],
    }

with open(os.path.join(HERE, "out", "evaluation_summary.json"), "w") as f:
    json.dump(all_summary, f, indent=2)
print("\nWritten out/evaluation_summary.json")
