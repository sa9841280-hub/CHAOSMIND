"""Blind evaluation: compares diagnosis rankings to hidden ground truth."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, ROOT)

with open(os.path.join(HERE, "ground_truth", "defects.json")) as f:
    gt = json.load(f)
defect_comps = set(f"{d['file'].replace('.py','')}::{d['function']}"
                   for d in gt["defects"])
# map file names: calc.py -> calc, stats.py -> stats, pipeline.py -> pipeline
defect_comps = set()
for d in gt["defects"]:
    mod = d["file"].replace(".py", "")
    defect_comps.add(f"{mod}::{d['function']}")

with open(os.path.join(HERE, "out", "diagnosis.json")) as f:
    diag = json.load(f)

rankings = diag["rankings"]
results = {}
for name, ranking in rankings.items():
    top1 = defect_comps & set(ranking[:1])
    top3 = defect_comps & set(ranking[:3])
    top5 = defect_comps & set(ranking[:5])
    results[name] = {
        "top1_hits": len(top1),
        "top3_hits": len(top3),
        "top5_hits": len(top5),
        "defects_found_top3": sorted(top3),
        "false_accusations_top3": [c for c in ranking[:3] if c not in defect_comps],
    }

print("Defect components (hidden until now):", sorted(defect_comps))
print()
for name, r in results.items():
    print(f"{name}: top1={r['top1_hits']} top3={r['top3_hits']} top5={r['top5_hits']}")
    print(f"  found in top3: {r['defects_found_top3']}")
    print(f"  false accusations in top3: {r['false_accusations_top3']}")
print()
print("Failing tests:", [t for t,o in diag["test_outcomes"].items() if o=="fail"])
print("Abstained components:", diag["abstain_components"])
print("Contradictions:", diag["contradictions"])

with open(os.path.join(HERE, "out", "evaluation.json"), "w") as f:
    json.dump({"defects": sorted(defect_comps), "results": results,
               "failing_tests": [t for t,o in diag["test_outcomes"].items() if o=="fail"],
               "abstain": diag["abstain_components"],
               "contradictions": diag["contradictions"]}, f, indent=2)
