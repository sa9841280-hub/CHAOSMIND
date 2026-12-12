# CHAOSMIND test discovery demonstration — report

## Method
Deterministic, model-free. Boundary-value analysis over a fixed numeric set
plus list shapes, differential testing against general mathematical reference
oracles, controlled in-process execution with tracing. No LLM, no network.

## Inputs generated
- random: 60 candidates, 7 failures, 0.002s
- boundary (simple): 88 candidates, 10 failures, 0.003s
- selected (boundary-value): 417 candidates, 21 failures, 0.017s

## Defects exposed (blind evaluation)
- calc::divide (previously hidden D1): now exposed by all three strategies.
- stats::mean (D2): exposed.
- pipeline::run (D3): exposed.

D1 was missed before because no existing test failed on divide-by-zero. The
differential oracle raises ZeroDivisionError while the target returns 0, so
the generated case (divide, x, 0) fails.

## False positives
- calc::compute reports 7 failing cases, but these are cascading failures from
  divide (compute delegates to divide). No independent defect in compute.
- No other non-defect component was flagged.

## Reproducibility
Selected strategy re-run produced identical failure counts and components: True.

## Evidence Layer V2 after discovery
- SBFL top-5: calc::divide, calc::compute, stats::mean, pipeline::run, calc::multiply.
- D1 SBFL score rose to 0.730 (was 0 before discovery).
- Combined suite now has 23 failing tests (2 original + 21 generated).

## Baseline comparison
| Strategy | generated | failures | defects exposed | time |
|---|---|---|---|---|
| random | 60 | 7 | 3/3 | 0.002s |
| boundary (simple) | 88 | 10 | 3/3 | 0.003s |
| selected | 417 | 21 | 3/3 | 0.017s |

## Remaining limitations
- False positives from cascading calls (compute) require call-graph de-duplication.
- Reference oracles encode general domain knowledge (e.g. divide-by-zero raises).
- Only synthetic fixture; no real repository validated.
- No calibrated accuracy claim.
```
