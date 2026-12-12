# Phase 2.9 — Prototype results

Development only. No evaluation access. No existing file modified except
README/ROADMAP (updated per phase instructions).

## 1. Architecture implemented

Package `src/chaosmind/evidence_v2/` with modules:
- evidence.py (EvidenceRecord, EvidenceState, Provenance)
- collection.py (StaticCollector, DynamicCollector, SBFLCollector)
- validation.py (provenance + contradiction checks)
- fusion.py (per-pair state fusion)
- uncertainty.py (decide_state, should_abstain)
- audit.py (AuditTrail)

States: known_correct, known_incorrect, incomplete, unknown.

## 2. Test results

10 new tests in tests/test_evidence_v2.py, all pass. Full suite: 171 tests pass
(161 prior + 10 new).

## 3. Adversarial outcomes (10 cases)

All 10 cases from PHASE_2_8_ADVERSARIAL_VALIDATION_SPEC implemented and pass:
missing, incorrect, swapped, incomplete, ambiguous, indirect, multiple causes,
contradictory, misleading high score, unknown. Per-case results in the test file.

## 4. False-confidence and abstention

- Misleading high SBFL score does not override a known_incorrect state.
- should_abstain returns True for unknown and incomplete states.
- No probability manufactured; no confidence score beyond the four states.

## 5. Known limitations

- Synthetic fixtures only; no Defects4J or external repo execution.
- SBFL is a ranking, not causality.
- Static collector does not resolve reflection or dynamic dispatch.
- No calibration evidence; confidence is qualitative.
- Passing synthetic tests does not establish real-world correctness.
