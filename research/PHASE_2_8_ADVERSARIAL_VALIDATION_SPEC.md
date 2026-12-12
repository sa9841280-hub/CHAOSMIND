# Phase 2.8 — Adversarial validation specification

Development only. No evaluation access. No existing file modified.

## 1. Purpose

Specify a reproducible, development-only adversarial suite for any future
diagnostic evidence layer. The suite must distinguish four outcomes:

- Known correct.
- Known incorrect.
- Incomplete.
- Unknown.

A structurally complete mapping must never automatically imply correctness.

## 2. Adversarial cases

1. Missing mappings: drop 30% of test-to-component edges.
2. Incorrect mappings: move 20% of edges to a wrong component.
3. Swapped references: exchange the component sets of two tests.
4. Incomplete dependency graphs: remove half the tests.
5. Ambiguous mappings: add 3 extra candidate components to 40% of tests.
6. Indirect references: add edges via a shared interface or base class.
7. Multiple possible causes: mark two components as jointly suspicious.
8. Misleading high-confidence evidence: one component appears in many tests
   but is not the faulty one.
9. Empty test selection: zero tests.
10. Excessively large candidate sets: Time-5-style explosion (9+ candidates).

## 3. Required detection behaviour

For each case the system must report one of: known correct, known incorrect,
incomplete, unknown. It must not silently produce a confident diagnosis.

- Missing mappings -> incomplete or unknown (not a confident wrong answer).
- Incorrect mappings -> known incorrect if a contradiction is detectable,
  else unknown.
- Ambiguous mappings -> unknown unless evidence resolves them.
- Empty selection -> unknown (abstain).
- Large candidate sets -> unknown unless narrowed by evidence.

## 4. Metrics

- Detection rate on adversarial cases.
- False alarms on benign cases.
- Missed incorrect references.
- Abstention frequency.
- Coverage vs. reliability.
- Calibration: does confidence track correctness on development cases?

## 5. Constraints

- No evaluation labels used for tuning.
- Bugs (not episodes) are the independent statistical unit.
- Negative results must be reported.
- The suite must be runnable offline, with no network.

## 6. Failure cases to include

The suite must include cases where the proposed solution also fails, such as
swapped references that produce no detectable contradiction. These must be
reported, not hidden.
