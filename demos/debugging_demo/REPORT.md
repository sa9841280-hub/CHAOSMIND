# CHAOSMIND debugging demonstration — report

## Execution instructions

```
cd CHAOSMIND/demos/debugging_demo
python diagnose.py      # collects evidence, writes out/diagnosis.json and out/report.md
python evaluate.py      # blind comparison against hidden ground truth
```

No network, no external repositories, no Defects4J, no LLM.

## Example input

A small target package `target/` with three modules (calc, stats, pipeline),
ten tests, and three independently documented defects (ground truth hidden
in ground_truth/defects.json, not read by diagnose.py).

## Diagnostic output (summary)

Failing tests: test_mean, test_pipeline.
SBFL top suspiciousness: stats::mean (1.0), pipeline::run (1.0),
calc::multiply (0.577).
Contradictions: 4 dynamic_vs_static conflicts.
Abstained components: calc::add, calc::compute, calc::multiply, stats::mean.

## Baseline comparison (top-3 defect hits out of 3 defects)

| Baseline | top-1 | top-3 | top-5 |
|---|---|---|---|
| random | 1 | 1 | 2 |
| static_only | 1 | 2 | 2 |
| sbfl_only | 1 | 2 | 2 |
| combined_evidence_v2 | 1 | 2 | 2 |

## Defects found

- stats::mean and pipeline::run appear in top-3 for static, SBFL, and combined.
- calc::divide (D1) is not surfaced: no failing test exercises it, so SBFL
  gives it score 0. The diagnostic correctly does not accuse it, but also
  cannot find it. This is a real limitation, not a manufactured success.

## Failure cases

- Abstention fired on stats::mean despite high SBFL, because evidence
  conflicts (dynamic vs static). The system refused to be confidently wrong.
- calc::multiply is a false accusation (appears in top-3) because run calls it.
- divide defect is invisible to all baselines because no test fails on it.

## Remaining limitations

- Defects without a failing test are not detectable by SBFL or coverage.
- SBFL threshold is uncalibrated.
- Synthetic fixture only; no real repository validated.
- No calibrated accuracy claim is made.
```
