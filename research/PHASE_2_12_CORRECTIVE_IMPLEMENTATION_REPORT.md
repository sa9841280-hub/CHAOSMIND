# Phase 2.12 — corrective implementation report

Development only. Evaluation remains CLOSED. No commit or push.

## 1. Blockers and corrections

B1 (known_incorrect semantics): decide_state now requires coverage_complete
for known_incorrect; otherwise incomplete. DynamicCollector accepts
coverage_complete set; fusion derives per-test completeness.

B2 (coupled tests): new independent oracle fixture
tests/fixtures/evidence_v2_oracle.py. Tests assert against ORACLE, not the
implementation ladder. Added oracle-isolation test scanning src for imports.

B3 (inferred edges): fusion tracks direct_static and inferred_static
separately. known_correct requires direct edge. Inferred-only -> incomplete.

B4 (contradiction detection): detect_contradictions reports
dynamic_vs_static and sbfl_high_without_coverage. validate_evidence extended
with SBFL provenance, duplicates, reproducibility checks.

B5 (uncalibrated scores): EvidenceRecord.suspiciousness field added (SBFL
sets it). Documented as uncalibrated. Threshold remains explicit param.

B6 (SBFL correlation): EvidenceRecord.correlated_with="dynamic_coverage" on
SBFL records. Fusion never counts SBFL as independent confirmation.

Additional risks R1-R6: collection_failures sentinels, SBFL boundaries,
unmeasured_tests helper, AuditTrail state/conflict counts, deduplication,
provenance checks.

## 2. Files changed (tracked modifications)

- src/chaosmind/evidence_v2/evidence.py (added suspiciousness, correlated_with)
- src/chaosmind/evidence_v2/collection.py (coverage_complete, SBFL metadata)
- src/chaosmind/evidence_v2/fusion.py (direct/inferred split, completeness,
  unmeasured_tests)
- src/chaosmind/evidence_v2/uncertainty.py (new decide_state signature)
- src/chaosmind/evidence_v2/validation.py (detect_contradictions,
  deduplicate_records, provenance checks)
- src/chaosmind/evidence_v2/audit.py (extended summary)
- src/chaosmind/evidence_v2/__init__.py (new exports)
- tests/test_evidence_v2.py (rewritten + new tests)
- architecture/DIAGNOSTIC_EVIDENCE_LAYER_V2_IMPLEMENTATION.md (updated)

## 3. Files created

- tests/fixtures/__init__.py
- tests/fixtures/evidence_v2_oracle.py
- research/PHASE_2_12_CORRECTIVE_IMPLEMENTATION_REPORT.md

## 4. Test results

- tests.test_evidence_v2: 33 tests, all pass.
- Full suite: 194 tests, all pass (baseline 171 + 23 new).
- No tests skipped or weakened.

## 5. Before/after behavior

Before: known_incorrect could be produced from incomplete dynamic coverage;
inferred edges equaled direct; contradictions only narrowly detected; SBFL
score exposed as weight; audit summary lacked counts.

After: known_incorrect requires verified coverage_complete; inferred edges
yield incomplete; contradictions detected across sources; SBFL marked
correlated and non-overriding; audit summary includes state and conflict
counts.

## 6. Remaining weaknesses

- known_incorrect still assumes complete coverage when verified; verification
  is caller-supplied, not independently checked.
- SBFL threshold remains arbitrary (documented, not calibrated).
- Oracle tests are still coupled in spirit; the independent oracle file
  defines expected states from semantics, but semantics and implementation
  share the same author.
- No real-repository validation; synthetic fixtures only.

## 7. Reproducibility

PYTHONPATH=src python -m unittest discover -s tests -t .

## 8. Final decision

A — all six blockers are corrected, independent tests pass, and the
architecture is ready for a bounded local fixture integration study.

- Git branch: main
- Commit inspected: e83e327
- Working tree: modified tracked files + new untracked files (not committed)
- Pushed: no
- Evaluation: CLOSED
