# Phase 2.11 — corrective engineering plan for evidence layer V2

Read-only planning phase. No existing file modified. No commit or push.

Source: research/PHASE_2_10_INDEPENDENT_AUDIT.md (six blockers) plus
additional risks found during planning.

## 1. The six blockers (verbatim from audit)

B1. known_incorrect semantics assume complete dynamic coverage; not validated.
B2. Adversarial tests are coupled to the implementation ladder; not independent.
B3. Inferred static edges are not distinguished in fusion.
B4. Validation contradiction detection is narrow.
B5. No calibration evidence for any confidence-like value.
B6. SBFL independence from dynamic coverage is assumed, not measured.

## 2. Per-blocker plan

### B1 — known_incorrect semantics

Affected files/functions:
- src/chaosmind/evidence_v2/uncertainty.py::decide_state (branch
  `(not comp_in_dynamic) and comp_in_static -> KNOWN_INCORRECT`).
- src/chaosmind/evidence_v2/fusion.py::fuse (computes cd/cs and calls
  decide_state).

Failure: static present + dynamic absent is labelled known_incorrect even when
static may be incomplete or dynamic coverage may be partial. The label claims
incorrectness that the evidence does not support.

Smallest correction: split the branch. If dynamic coverage is verified complete
for that test (a new `coverage_complete` flag), keep known_incorrect. Otherwise
label incomplete or unknown. Default to incomplete when completeness is unknown.

New tests: case where static says reachable but coverage is flagged incomplete
-> state must not be known_incorrect. Case where coverage is verified complete
-> known_incorrect allowed.

Acceptance: no known_incorrect without verified coverage completeness.

### B2 — coupled adversarial tests

Affected files/functions:
- tests/test_evidence_v2.py (test_ten_adversarial_cases and others).

Failure: expected states are written as the implementation's own ladder. A
trivial constant implementation would pass.

Correction: rewrite tests against an independent expected-state table defined
in a separate fixture file (new file, e.g. tests/fixtures/evidence_v2_oracle.py)
that is not imported by production code. The production code must not reference
the oracle. Expected states must be justified by the evidence semantics, not
by the implementation.

Oracle isolation: the oracle file is test-only. Production modules must not
import it. Add a grep-based check in tests that fails if any production module
imports the oracle module.

### B3 — inferred vs direct static edges

Affected files/functions:
- src/chaosmind/evidence_v2/collection.py::StaticCollector (records
  direct=True/False and raw edge type, but fusion ignores it).
- src/chaosmind/evidence_v2/fusion.py::fuse (treats all static records as
  has_static/comp_in_static).

Failure: an inferred edge can promote a pair to known_correct or
known_incorrect with the same weight as a direct edge.

Correction: fusion should track separate sets `direct_static_by_test` and
`inferred_static_by_test`. State rules: known_correct requires a direct static
edge plus dynamic presence. An inferred-only edge plus dynamic presence yields
incomplete (not known_correct). known_incorrect from inferred alone is not
allowed.

New tests: inferred-only edge with dynamic presence -> incomplete, not
known_correct.

### B4 — narrow contradiction detection

Affected files/functions:
- src/chaosmind/evidence_v2/validation.py::validate_evidence (only flags a
  resolved record followed by an unresolved one with the same key).

Failure: does not detect static-vs-dynamic contradictions or
SBFL-without-coverage.

Correction: extend validate_evidence to accept paired source groups, or add a
new function `detect_contradictions(records)` that reports conflicts per
(subject, target) across source types. Keep validation read-only (no mutation).

New tests: static present + dynamic absent for same pair -> conflict reported.

### B5 — uncalibrated scores

Affected files/functions:
- src/chaosmind/evidence_v2/collection.py::SBFLCollector (weight = Ochiai
  score, used as sbfl_high flag).
- src/chaosmind/evidence_v2/fusion.py (sbfl_high_threshold default 0.5).

Failure: a suspiciousness score is treated as a high/low flag with an
arbitrary threshold. No calibration evidence exists.

Correction: rename weight to `suspiciousness` (not probability), document that
it is uncalibrated, and require the threshold to be passed explicitly by the
caller with a documented justification. Do not expose it as confidence. Keep
SBFL as a non-overriding flag.

New tests: threshold boundary behaviour; SBFL alone never changes state.

### B6 — SBFL/dynamic correlation

Affected files/functions:
- src/chaosmind/evidence_v2/fusion.py (sbfl_high set and conflict handling).
- src/chaosmind/evidence_v2/collection.py::SBFLCollector.

Failure: SBFL and dynamic coverage share underlying observations; treating
SBFL as an independent confirmation would inflate confidence.

Correction: record a `correlated_with` field on SBFL records naming the
dynamic source. Fusion must not count SBFL as an independent confirmation. The
existing behaviour (flag only, no state override) is correct; make it explicit
and tested.

New tests: SBFL high + dynamic present must not raise state beyond what
dynamic+static support.

## 3. Additional risks found during planning

R1. DynamicCollector cannot distinguish a genuinely empty run from failed
    instrumentation unless collection_failures is used. Plan: require callers
    to pass collection_failures explicitly; default unknown for unreported tests.

R2. SBFL with empty all_tests or zero failed tests: score 0.0, not tested.
    Plan: add boundary tests and document the degenerate cases.

R3. collection_failures produce sentinel records with target=None; fusion
    silently drops them (no pair). Plan: fusion should report unmeasured tests
    in a separate `unmeasured` list.

R4. AuditTrail.summary lacks conflicts and per-state counts. Plan: extend
    summary to include state counts and conflict counts.

R5. validate_evidence does not check direct/inferred consistency or SBFL
    provenance. Plan: add checks for missing reproducibility and for
    SBFL records lacking known_limitations.

R6. No handling of duplicate records. Plan: deduplicate by
    (source_type, subject, target, collection_method) in validation.

## 4. Independent testing strategy

- Oracle fixture file separate from production code.
- Tests assert states based on evidence semantics, not implementation details.
- Add a test that a trivial constant implementation (returning a fixed state)
  would fail the independent oracle suite.
- Add property-style checks: missing evidence never yields known_correct or
  known_incorrect; static-only never yields known_correct.

## 5. Oracle-isolation strategy

- Production modules import only from within evidence_v2.
- Test-only oracle module lives under tests/ and is never imported by src/.
- Add an automated check (in tests) that scans src/chaosmind/evidence_v2/
  for imports of the oracle module and fails if found.

## 6. Strict state semantics (proposed)

- known_correct: direct static edge present AND dynamic presence verified AND
  no contradiction. Requires both sources; neither alone suffices.
- known_incorrect: direct static edge present AND dynamic coverage verified
  complete AND component not executed. Requires verified completeness.
- incomplete: exactly one independent source supports the pair, or an inferred
  (non-direct) edge is involved.
- unknown: conflict, insufficient data, or no independent ground truth.

Missing evidence -> unknown or incomplete, never known_correct or
known_incorrect.

## 7. Acceptance criteria

A1. No known_incorrect without verified coverage completeness.
A2. Inferred edges cannot produce known_correct.
A3. SBFL alone never changes state.
A4. SBFL never counted as independent confirmation.
A5. Missing evidence never interpreted as negative.
A6. Independent oracle tests pass and a constant implementation fails them.
A7. validate_evidence reports static/dynamic/SBFL contradictions.
A8. AuditTrail reports state and conflict counts.
A9. All existing 171 tests still pass.

## 8. Recommended implementation order

1. B3 (direct vs inferred) — foundational; changes fusion inputs.
2. B1 (known_incorrect semantics) — depends on B3 and a completeness flag.
3. B4 (contradiction detection) — extends validation.
4. B6 (SBFL correlation) — metadata + tests.
5. B5 (uncalibrated score naming/threshold) — documentation + API.
6. B2 (independent oracle tests) — last, validates all above.
7. R1-R6 (additional risks) — alongside the above.

## 9. Estimated scope and risks

Scope: ~6 small module edits + 1 new test fixture file + test rewrites.
No new dependencies. No external repositories.

Risks:
- Changing known_incorrect semantics may break the existing 10 adversarial
  tests; those must be rewritten against the independent oracle.
- Adding a coverage_complete flag changes the DynamicCollector API.
- The threshold for SBFL remains arbitrary; documenting it does not calibrate it.

## 10. Conditions required before integration

- All acceptance criteria A1-A9 met.
- Independent oracle suite passes and constant implementation fails.
- At least one additional adversarial case from section 8 of the audit added.
- Documentation updated to state that labels are valid only in synthetic
  fixtures until real-ground-truth validation.

## Final decision

A — all blockers have a precise and technically defensible correction plan.

Each of the six blockers maps to a specific file, function, root cause, smallest
correction, new tests and acceptance criterion. No blocker requires
fundamental redesign; all are localised engineering corrections.

- Files changed: only research/PHASE_2_11_CORRECTIVE_ENGINEERING_PLAN.md (new)
- Working tree: one untracked file; no tracked file modified
- Commit/push: none
