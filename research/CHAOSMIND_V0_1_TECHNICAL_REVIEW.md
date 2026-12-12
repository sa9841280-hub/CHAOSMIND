# CHAOSMIND v0.1 — Technical Review

Development only. Evaluation remains closed. No commit or push was made for
this consolidation.

## 1. Purpose and scope

This document gives an independent engineer the information needed to
inspect, execute, reproduce and evaluate CHAOSMIND v0.1. It does not rewrite
or replace the historical phase reports in `research/`. Those reports remain
the primary record of each phase's measurements and decisions.

## 2. What CHAOSMIND can do today

1. Run a controlled, deterministic experiment-selection benchmark on 48
   synthetic tasks with six pre-registered policies plus one exploratory
   policy and a follow-up shuffled baseline.
2. Collect and fuse diagnostic evidence from three sources (static call
   graph, dynamic coverage, SBFL) for small synthetic Python targets.
3. Detect contradictions between evidence sources and abstain instead of
   producing a confident wrong answer.
4. Generate tests from boundary values and a differential oracle and expose
   previously hidden defects.
5. Demonstrate the above across three independent synthetic fixtures.
6. Produce auditable reports and JSON artifacts for every run.

## 3. Repository and working tree status

- Repository root: `CHAOSMIND/`.
- Git branch: `main`.
- Last committed commit: `e83e327` (Phase 2.9).
- Uncommitted tracked modifications: 9 files (Phase 2.12 evidence layer
  corrections and tests).
- Untracked files: `demos/`, `tests/fixtures/`,
  `research/PHASE_2_10_INDEPENDENT_AUDIT.md`,
  `research/PHASE_2_11_CORRECTIVE_ENGINEERING_PLAN.md`,
  `research/PHASE_2_12_CORRECTIVE_IMPLEMENTATION_REPORT.md`.
- No commit or push was performed during this consolidation.

## 4. Architecture

### 4.1 Core benchmark (`src/chaosmind/`)

- `benchmark/` — task model and deterministic generator (48 tasks).
- `policies/` — six pre-registered policies, baselines, falsification,
  information gain.
- `inference/` — exact and sampled expected information gain.
- `hypotheses/` — posterior update with a probability floor.
- `evaluation/` — metrics, order-bias, stats, benchmark runner.
- `experiments/` — runner and environment fingerprint.
- `reproducibility/` — seeding.
- `reporting/` — report generation.
- `cli.py` — command-line interface.

### 4.2 Diagnostic evidence layer v2 (`src/chaosmind/evidence_v2/`)

- `evidence.py` — `EvidenceRecord` (source, target, test, weight,
  suspiciousness, correlated_with, provenance).
- `collection.py` — `StaticCollector`, `DynamicCollector`,
  `SBFLCollector`.
- `fusion.py` — `fuse` into per-(test, component) states; tracks direct
  vs inferred static edges; completeness.
- `uncertainty.py` — `decide_state` with abstention.
- `validation.py` — `validate_evidence`, `detect_contradictions`,
  `deduplicate_records`.
- `audit.py` — `AuditTrail` with state and conflict counts.
- `__init__.py` — public exports.

### 4.3 Demonstrations (`demos/`)

- `debugging_demo/` — target with three defects, diagnose, evaluate,
  discover, evaluate_discovery.
- `generalization_demo/` — three fixtures, harness, evaluate.

### 4.4 Tests

- `tests/` — 161 baseline tests plus 33 evidence v2 tests (194 total on
  the working tree).
- `tests/fixtures/evidence_v2_oracle.py` — test-only independent oracle.
  It is never imported by `src/`. A test scans `src/` to enforce this.

## 5. Experiment methodology

### 5.1 Phase 1 benchmark

- Master seed: `20260101` for task generation.
- Task ids derived from split, family and index.
- Replicate seeds derived by SHA-256 from task, policy, budget and
  replicate.
- One `random.Random` stream per episode, seeded from that value.
- Deterministic tie-breaking in every policy.
- Fixed bootstrap seed for every interval.
- Environment fingerprint in `manifest.json`.
- Budgets: low 15%, medium 35%, high 65% of the cost of running every
  experiment once.
- Unit of analysis: the task (replicates averaged first, then 24 task
  means compared).

### 5.2 Evidence layer v2

- Three evidence sources: static call graph, dynamic coverage, SBFL.
- Fusion tracks direct vs inferred static edges separately.
- `known_incorrect` requires verified `coverage_complete`.
- Contradiction detection reports `dynamic_vs_static` and
  `sbfl_high_without_coverage`.
- SBFL is marked `correlated_with="dynamic_coverage"` and never counts as
  independent confirmation.
- Abstention is a valid and preferred outcome.

### 5.3 Hidden-defect discovery

- Boundary-value analysis over a fixed numeric set plus list shapes.
- Differential testing against general mathematical reference oracles.
- Controlled in-process execution with tracing.
- No LLM, no network.

### 5.4 Generalization

- Three independent fixtures: numerical, dataproc, stateflow.
- Three strategies: random, boundary, selected.
- Deterministic shuffle with seed 99.
- Budget cap of 150 candidates for the random strategy.
- Equal-budget claim: the random strategy is capped at 150 candidates;
  boundary and selected generate smaller candidate sets and execute all of
  them. Execution counts are therefore not equal across strategies. This is
  documented as a limitation, not a measured equality.

## 6. Results

### 6.1 Phase 1 (committed)

- Information-guided selection beats the strong scripted baseline on the
  held-out split at the medium budget. See
  [research/PHASE_1_RESULTS.md](PHASE_1_RESULTS.md).

### 6.2 Phase 1.1 (committed, exploratory)

- Declared task order is unusually good; cost-aware selector still wins
  against a shuffled baseline.

### 6.3 Phase 2 decisions (committed where noted)

- Phase 2.5: B (more development required).
- Phase 2.6: B (no accuracy gain from abstention).
- Phase 2.7: C (fundamental redesign required).
- Phase 2.8: A (replacement architecture specified).
- Phase 2.9: A (prototype passes adversarial tests).
- Phase 2.10: B (weaknesses must be corrected; report only, uncommitted).
- Phase 2.11: A (all blockers have a precise correction plan; report only,
  uncommitted).
- Phase 2.12: A (all six blockers corrected; uncommitted).

### 6.4 Debugging demo

- Failing tests: test_mean, test_pipeline.
- SBFL top before discovery: stats::mean, pipeline::run, calc::multiply.
- Contradictions: 4 dynamic_vs_static conflicts.
- Abstained components: calc::add, calc::compute, calc::multiply,
  stats::mean.
- Baseline top-3 defect hits out of 3: random 1, static_only 2,
  sbfl_only 2, combined_evidence_v2 2.
- After discovery: D1 (calc::divide) SBFL 0.730; 23 failing tests in
  combined suite.

### 6.5 Discovery demo

- random: 60 candidates, 7 failures.
- boundary (simple): 88 candidates, 10 failures.
- selected: 417 candidates, 21 failures.
- All three strategies expose all 3 defects.
- False positive: calc::compute (cascading from divide).

### 6.6 Generalization demo

| Fixture | random | boundary | selected |
| --- | --- | --- | --- |
| numerical | 3/3 | 3/3 | 3/3 |
| dataproc | 2/3 | 3/3 | 3/3 |
| stateflow | 3/3 | 3/3 | 3/3 |

- Reproducible = True for all fixtures (selected strategy re-run).
- False positives: pipeline::run_pipeline (numerical),
  pipeline::process (dataproc). None in stateflow.
- Abstention fired on defect components in all fixtures.

## 7. Independent review readiness

- Ground truth is kept separate from diagnostic execution:
  - Demos store defects in `ground_truth/defects.json`; `diagnose.py` does
    not read them; `evaluate.py` does.
  - Evidence v2 tests use `tests/fixtures/evidence_v2_oracle.py`, which
    is never imported by `src/`.
- Reports distinguish defects from cascading failures (documented false
  positives).
- Equal execution budgets are claimed where applicable; the generalization
  demo's budget equality is not strictly enforced in execution count (see
  5.4).
- Metrics are calculated by the standard benchmark code; SBFL scores are
  documented as uncalibrated.
- Diagnostic evidence is traceable to its source via `AuditTrail` and
  provenance fields.
- Limitations and failed experiments are visible (Phase 2.5 B, 2.6 B,
  2.7 C, 2.10 B).
- No synthetic result is presented as real-world validation.

## 8. Reproducibility evidence

### 8.1 Fresh checkout (verified 2026-12-12)

A clean worktree was created at commit `e83e327` using
`git worktree add`. Result:

```text
PYTHONPATH=src python -m unittest discover -s tests -t .
Ran 171 tests in 6.476s
OK
```

Core commands also work: `python -m chaosmind list-tasks`,
`python -m chaosmind run-task --task dev-balanced-00`.

### 8.2 Working tree (verified 2026-12-12)

```text
PYTHONPATH=src python -m unittest discover -s tests -t .
Ran 194 tests in 6.519s
OK
```

Demo commands verified:

```text
cd demos/debugging_demo
python diagnose.py      # OK
python evaluate.py      # OK
python discover.py      # OK, Reproducible: True
python evaluate_discovery.py  # OK

cd demos/generalization_demo
python harness.py       # OK, reproducible True for all fixtures
python evaluate.py      # OK
```

### 8.3 Reproducibility mechanisms

- Fixed master seed `20260101`.
- Task ids derived from split, family, index.
- Replicate seeds derived by SHA-256.
- One `random.Random` stream per episode.
- Deterministic tie-breaking in every policy.
- Fixed bootstrap seed.
- Environment fingerprint in `manifest.json`.

## 9. Dependencies and installation

- Python 3.10 or newer (3.12 used for development).
- No third-party Python packages.
- No GPU, no network, no API key, no language model, no paid service.
- Defects4J container image `chaosmind/d4j:3.0.1` is only needed for the
  Phase 2 Defects4J study, not for the core or demos.
- Install: `export PYTHONPATH=src` or `pip install -e .`.

## 10. What prevents external developers from using it

1. No license chosen; reuse terms are unclear.
2. No continuous integration (`.github/workflows/` is empty).
3. Some documentation still describes an earlier design-only phase.
4. Latest diagnostic work and all demonstrations live only in the
   uncommitted working tree.
5. `PYTHONPATH=src` is required unless an editable install is done.
6. No type-checking or linting configuration is committed.

## 11. Most important remaining technical risks

1. Mapping precision of the diagnostic model is unknown; no independent
   ground truth without dynamic tracing.
2. SBFL threshold is uncalibrated and arbitrary.
3. Cascading calls inflate component suspicion (false positives).
4. Oracle tests share an author with the implementation.
5. No real-repository validation; synthetic fixtures only.
6. Equal-budget claim in the generalization demo is not strictly enforced
   in execution count.
7. Container-based runtime census incomplete (11 of 399 classes measured).

## 12. Readiness decision

**B — Some reproducibility or documentation problems remain.**

Reasons: the latest diagnostic changes and all demonstrations are not in
committed history, so a fresh clone reproduces only the core (171 tests),
not the full working tree (194 tests) or the demos. No license and no
continuous integration are configured. These are documentation and
distribution gaps, not fundamental correctness failures: the working tree
reproduces end to end, and all tests pass.

## 13. Files to inspect first

- `README.md` — top-level overview.
- `src/chaosmind/evidence_v2/` — diagnostic evidence layer.
- `tests/test_evidence_v2.py` — 33 tests with independent oracle.
- `tests/fixtures/evidence_v2_oracle.py` — test-only oracle.
- `demos/debugging_demo/` — first debugging demonstration.
- `demos/generalization_demo/` — generalization demonstration.
- `research/PHASE_2_12_CORRECTIVE_IMPLEMENTATION_REPORT.md` — latest phase.
- `research/PHASE_2_10_INDEPENDENT_AUDIT.md` — independent audit.
- `research/PHASE_2_11_CORRECTIVE_ENGINEERING_PLAN.md` — corrective plan.
- `docs/EXPERIMENT_REPRODUCTION.md` — reproducibility guide.
- `ARCHITECTURE.md` — architecture design.
