# Diagnostic evidence layer v2 — implementation (minimal prototype)

Status: minimal prototype. No existing file modified except README/ROADMAP.

## 1. Modules

- evidence.py: EvidenceRecord (source_type, origin, subject, target,
  collection_method, direct, known_limitations, reproducibility, weight, raw,
  unresolved, conflict) and EvidenceState enum.
- collection.py: StaticCollector (typed edges, direct/inferred, unresolved),
  DynamicCollector (observed coverage, empty-set sentinel, collection failures),
  SBFLCollector (Ochiai, ranking only).
- validation.py: provenance completeness and contradiction detection.
- fusion.py: per (test, component) state from combined evidence.
- uncertainty.py: decide_state and should_abstain.
- audit.py: AuditTrail summary.

## 2. Rules enforced

- Missing evidence -> unknown/incomplete, never negative.
- Structural completeness does not imply correctness.
- Conflicting evidence stays visible in conflicts list.
- High SBFL score does not override contradictory coverage.
- Abstention allowed.
- No manufactured probabilities.
- known_incorrect requires verified coverage completeness.
- Inferred edges cannot produce known_correct.
- SBFL is correlated with dynamic coverage, not independent.

## 3. Extension points

New evidence sources can be added by emitting EvidenceRecord with a new
source_type; fusion and validation are source-agnostic.

## 4. Tests

tests/test_evidence_v2.py: 10 tests, all pass.
