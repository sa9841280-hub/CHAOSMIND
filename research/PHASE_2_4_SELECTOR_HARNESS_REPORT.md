# Phase 2.4 — Development-only selector harness

Status: **implemented and calibrated on the three development bugs, 2026-12-12.**
No evaluation bug was touched. No hypothesis was changed after seeing results.

## 1. Design

The harness ports the Phase 1 selection framework to real-world bugs, with the
same isolation rule: a policy sees only the policy view (hypotheses, tests,
likelihood, prior, costs); the ground truth (modified class) is held by the
evaluator. Concretely:

- Hypotheses = candidate source classes from the Phase 2.4 reference map that
  appear in at least one test's candidate set (plus the true class if missing).
- Tests = mapped test classes, with measured execution costs.
- Likelihood = `P(test fails | class is buggy)` = `1 - epsilon` if the test's
  candidate set contains the class, else `epsilon` (epsilon = 0.05). This is a
  deliberate simplification of the reference map; it is not learned from patches.
- Prior = uniform (as specified in the protocol).
- Ground truth = the modified class, used only to score, only on development bugs.
- Outcomes are deterministic given the ground truth (fail if the class is in
  the test's candidate set, else pass). No noise injection was added.
- Budget = 35% of the total cost of running every test once.
- Random seed: `derive_seed` (SHA-256 based) over (task seed, replicate, policy,
  bug id). Reproducible across machines.

Baselines implemented (no extras):

1. `random` — uniform among affordable tests.
2. `declared_order` — tests in sorted (declared) order.
3. `greedy_fail` — maximise `P(fail) = sum_h p(h) * L[h][t]`.
4. `eig_cost_blind` — maximise expected information gain.
5. `eig_cost_aware` — maximise EIG / cost.

Module: `src/chaosmind/realworld/selector_harness.py`.

## 2. Inputs

- Reference map: `experiments/phase2/phase2_4/refmap_*.json`
- Costs: per-class execution seconds from the container pilot (3 classes per
  bug). Unmeasured classes receive the median measured cost for that bug.
  This is a limitation; full per-class timing is future work.
- Ground truth (dev only): Lang-63 = `DurationFormatUtils`,
  Lang-28 = `NumericEntityUnescaper`, Time-5 = `Period`.

## 3. Calibration results (budget = 35%, seed = 0)

| Bug | H | T | random mass | declared mass | greedy_fail mass | eig_blind mass | eig_aware mass |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Lang-63 | 76 | 130 | 0.027 | 0.026 | 0.655 | 0.655 | 0.655 |
| Lang-28 | 83 | 92 | 0.022 | 0.018 | 0.412 | 0.037 | 0.412 |
| Time-5 | 122 | 143 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

Top-1 accuracy (truth class is the argmax posterior):

| Bug | random | declared | greedy_fail | eig_blind | eig_aware |
| --- | --- | --- | --- | --- | --- |
| Lang-63 | no | no | yes | yes | yes |
| Lang-28 | no | no | yes | no | yes |
| Time-5 | yes | yes | yes | yes | yes |

## 4. Observations (development only)

- On Lang-63 and Lang-28 the information/greedy baselines clearly beat random
  and declared order. This is the expected direction but is measured, not
  assumed.
- On Lang-28, `eig_cost_blind` fails to identify the true class (posterior
  mass 0.037) while `eig_cost_aware` succeeds (0.412). This is a real,
  non-trivial difference between two baselines and is reported as-is.
- On Time-5 every policy reaches posterior mass 1.000 because the reference
  map gives almost every test a candidate set containing `Period`. The task is
  too easy under this likelihood model; this is a limitation of the model,
  not a result. Time-5 should not be used to claim superiority.
- `greedy_fail` matches or beats the EIG variants on these three bugs. This is
  a development-only observation and is not a claim about the hypothesis.

## 5. Runtime and overhead (from the container)

From `experiments/phase2/phase2_3` and the Phase 2.4 pilot:

- Checkout: 3.3-3.6 s, 14-35 MB per bug.
- Compile: 4.1-6.2 s.
- Class run: 0.47-1.27 s (Lang ~0.48-0.53, Time ~1.0-1.27).
- Fixed Ant/JVM overhead vs. class execution: Lang 87.8%, Time 85.7%.
- Peak container memory: 727-781 MB. Peak `/work`: 203 MB.
- Selection computation overhead in Python: < 0.01 s per episode (measured
  `selection_seconds` ~0.00). Selection is not a bottleneck.

## 6. Reproducibility

- Same seed produces identical traces (verified for `eig_cost_blind` across
  seeds 0, 1, 2 on all three bugs: identical posterior mass, top-1 and test
  count).
- Seeds are derived by hashing, not offset addition, so policy streams are
  independent.
- Full traces stored: `experiments/phase2/phase2_4/calib_*.json`.

## 7. Failures and invalid experiments

- `org.joda.time.chrono.gj.TestGregorianChronology` executes 0 tests and is
  recorded as `invalid`. The harness tolerates this (mapped tests with zero
  candidates are excluded; invalid classes are skipped), matching the Phase 2.3
  finding.
- The likelihood model is deterministic and coarse; it does not model test
  noise or flakiness. Real test outcomes may differ.

## 8. Remaining blockers before evaluation

1. Per-class cost measurement for all tests (only 3 per bug measured).
2. A finer reference map (method-level, not class-level) to reduce the
   Time-5 candidate explosion.
3. A noise model for test outcomes.
4. Frozen development-derived runtime constants (recorded here but not yet
   locked in a config file).
5. No evaluation bug has been touched; evaluation remains on hold.

## 9. Reproducibility and tests

- Module: `src/chaosmind/realworld/selector_harness.py`
- Tests: `tests/test_reference_map.py` (2 tests, skipped if checkouts absent)
- Full suite: 161 tests pass.
- Calib outputs: `experiments/phase2/phase2_4/calib_*.json`
