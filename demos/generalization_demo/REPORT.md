# CHAOSMIND generalization demonstration — report

## Fixtures
1. Numerical (mathops, pipeline): defects clamp, safe_sqrt, normalize.
2. Data processing (transform, aggregate, pipeline): defects filter_nulls, group_by, top_n.
3. State management (machine, workflow): defects transition, retry_count, run_workflow.

Equal budget: 150 executions per strategy per fixture, deterministic shuffle (seed 99).

## Results (unique defects exposed)

| Fixture | random | boundary | selected |
|---|---|---|---|
| numerical | 3/3 | 3/3 | 3/3 |
| dataproc | 2/3 | 3/3 | 3/3 |
| stateflow | 3/3 | 3/3 | 3/3 |

## Evidence Layer V2 after discovery
- numerical: defects in top3 = 2/3 (safe_sqrt ranked 4th); 3 contradictions; abstained on all 4 executed components.
- dataproc: defects in top3 = 3/3; 3 contradictions; abstained on all 4.
- stateflow: defects in top3 = 3/3; 0 contradictions; abstained on all 3 defects.

## False positives
- Cascading components flagged: pipeline::run_pipeline (numerical), pipeline::process (dataproc). No false positives in stateflow.

## Reproducibility
All three fixtures: selected strategy reproducible = True.

## Limitations
- Random input generation missed group_by in dataproc (2/3) under the same budget.
- Cascading calls inflate component suspicion (false positives).
- Static edges derived from AST of original tests only; generated tests have no static evidence.
- No calibrated accuracy claim; synthetic fixtures only.
```
