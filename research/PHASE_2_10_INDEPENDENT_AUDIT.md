# Phase 2.10 — Independent technical audit of evidence layer V2

Read-only audit. No existing file modified. No commit or push.

Commit inspected: e83e327. Tests run: 171 pass (161 prior + 10 new).

## 1. Executive conclusion

Evidence Layer V2 is a small, deterministic, well-isolated prototype. It does not
leak evaluation labels into collection or fusion. However, several semantic
weaknesses mean it is not yet trustworthy for integration without correction.
Selected decision: B.

## 2. Files and modules inspected

- src/chaosmind/evidence_v2/evidence.py
- src/chaosmind/evidence_v2/collection.py
- src/chaosmind/evidence_v2/validation.py
- src/chaosmind/evidence_v2/fusion.py
- src/chaosmind/evidence_v2/uncertainty.py
- src/chaosmind/evidence_v2/audit.py
- src/chaosmind/evidence_v2/__init__.py
- tests/test_evidence_v2.py

Data flow: collectors emit EvidenceRecord objects -> validate_evidence checks
provenance and a narrow contradiction condition -> fuse groups records by
(subject, target) and calls decide_state -> should_abstain maps state to
abstain/not -> AuditTrail stores records and states.

## 3. Source-code findings

3.1 Hidden assumptions
- decide_state (uncertainty.py) assumes that when both static and dynamic data
  exist for a test, static is authoritative about reachability and dynamic is
  authoritative about execution. If static is incomplete, a reachable-but-not-
  executed component is marked known_incorrect. This can be wrong when static
  simply missed the edge.
- SBFLCollector (collection.py) assumes failed_tests and all_tests sets are
  accurate and mutually consistent. It does not validate inputs.
- DynamicCollector treats an empty coverage set as "ran but executed nothing"
  via a sentinel record. It cannot distinguish a genuinely empty run from
  failed instrumentation unless the caller uses collection_failures.

3.2 Hardcoded answers
- No literal hardcoded answers were found. However, the state machine in
  decide_state is a fixed ladder. The adversarial tests encode the same ladder,
  so a trivial implementation returning those constants would pass.

3.3 Information leakage
- None found between modules. Collectors, fusion and uncertainty communicate
  only through EvidenceRecord and plain sets. No shared mutable oracle.

3.4 Unsupported confidence claims
- No numeric confidence is produced. States are qualitative. SBFL weight is a
  suspiciousness score, not a probability. This is appropriate.

3.5 Missing evidence as negative evidence
- fusion.py treats dynamic absence of a component (when the test has dynamic
  data) as negative evidence in the known_incorrect branch. This is the one
  place where absence is interpreted negatively. It is defensible only if
  dynamic coverage is complete for that test.

3.6 Conclusions exceeding evidence
- known_correct requires static and dynamic agreement. That is reasonable.
- known_incorrect (static yes, dynamic no) exceeds what the evidence supports
  when static may be incomplete.

## 4. Oracle isolation analysis

The adversarial tests build records directly with StaticCollector,
DynamicCollector and SBFLCollector. No test-answer label flows into collection,
validation, fusion or uncertainty. The only outcome-derived input is SBFL's
failed_tests/all_tests, which is the defined input of a spectrum method and is
not used as ground truth for state assignment. Oracle isolation holds at the
code level. However, the tests are coupled to the implementation: they assert
the exact states the ladder produces, so they would not detect a wrong ladder.

Code paths checked:
- StaticCollector.collect: only edges/inferred/unresolved inputs.
- DynamicCollector.collect: only coverage dict and collection_failures.
- SBFLCollector.collect: failed_tests, all_tests, component_tests.
- fuse: records only.
- decide_state: booleans only.
- should_abstain: state only.

## 5. Evidence-independence analysis

- Static and dynamic are treated as independent in decide_state (both must
  agree for known_correct). The code does not model correlation between them.
- SBFL derives from coverage and outcomes, so it is not independent of
  dynamic coverage. The implementation acknowledges this by making SBFL a
  non-overriding flag (sbfl_high_without_coverage conflict). Good.
- Static dependencies do not imply runtime execution; the code keeps them as
  separate sources. Good.
- Coverage does not imply causality; SBFL is labelled "ranking, not causality".
  Good.
- A suspiciousness score is not treated as a probability. Good.

Gap: no explicit dependency declaration between sources; a future source
could be added without stating its correlation with existing ones.

## 6. Four-state semantic audit

- known_correct: static present AND dynamic present for the same pair. Requires
  both sources; reasonable but assumes both are complete.
- known_incorrect: static present AND dynamic absent (test has dynamic data).
  Requires trusting static reachability and complete dynamic coverage.
- incomplete: exactly one source has the pair. Reasonable.
- unknown: conflict or no data. Reasonable.

Restriction: these labels are meaningful only within the synthetic fixture
world where static and dynamic are treated as authoritative. They are not
validated against real execution. This restriction must be documented before
integration.

Contradiction handling: fusion records dynamic_vs_static and
sbfl_high_without_coverage conflicts. Abstention fires on unknown and
incomplete. Good.

## 7. Ten-case adversarial test audit

All ten cases from PHASE_2_8_ADVERSARIAL_VALIDATION_SPEC are implemented in
test_ten_adversarial_cases. Each case exercises a distinct state transition.
Expected answers are derived from the same ladder, so they are not
independently established. A trivial hardcoded implementation could pass.
Untested variations: multiple tests sharing a component, partial coverage
failure mid-run, SBFL with zero failed tests, duplicate records, inferred-edge
distinction in fusion (inferred is treated identically to direct static).

## 8. Additional uncovered failure scenarios

- SBFLCollector with empty all_tests: denom fallback avoids division by zero
  but produces score 0.0; not tested.
- SBFL with no failed tests: score 0.0 for all; not tested.
- DynamicCollector collection_failures produce unresolved sentinels; fusion
  marks has_dyn True but no pair, so they vanish from output; not tested.
- validate_evidence contradiction detection only flags a resolved record
  followed by an unresolved one with the same key; it does not detect
  static-vs-dynamic contradictions (fusion does that separately).
- AuditTrail.summary does not report conflicts or states breakdown.
- Static inferred edges are not distinguished from direct edges in fusion
  (both set has_static and comp_in_static True).

## 9. Test results

- tests.test_evidence_v2: 10 tests, all pass.
- Full suite: 171 tests, all pass.
- Deterministic: no randomness; isolated: no shared mutable state.

## 10. Integration-readiness assessment

Smallest sensible next experiment: a controlled local fixture study using
hand-built static/dynamic/SBFL inputs with known expected states, before any
real repository integration.

Must integrate:
- EvidenceRecord provenance validation.
- Static collector with typed edges.
- Dynamic collector with coverage.
- SBFL collector.
- Fusion and abstention.
- Audit trail.

Must remain disabled:
- Defects4J and external repositories.
- Evaluation split.
- Autonomous modification.
- Any LLM or paid service.

Safe data: synthetic fixtures only.

Baseline comparisons: name-based map (failed model), random, declared order.

Measurements: correct/incorrect/incomplete/unknown counts, false-confidence
rate, abstention rate, contradiction detection rate, evidence coverage, runtime
overhead.

Failure criteria: known_incorrect produced without complete dynamic coverage;
confidence exceeding evidence; abstention not firing on unknown.

Justification to move to a real repository: mapping precision measured against
dynamic coverage ground truth on at least one development bug, with
independently established expected states.

## 11. Exact remaining blockers

1. known_incorrect semantics assume complete dynamic coverage; not validated.
2. Adversarial tests are coupled to the implementation ladder; not independent.
3. Inferred static edges are not distinguished in fusion.
4. Validation contradiction detection is narrow.
5. No calibration evidence for any confidence-like value.
6. SBFL independence from dynamic coverage is assumed, not measured.

## Final decision

B — Some weaknesses must be corrected before integration.

Justification: the prototype is clean, deterministic and oracle-isolated, but
its state semantics (especially known_incorrect) rest on assumptions about
completeness that are not validated, and its tests are coupled to the
implementation rather than to an independent oracle. These must be corrected
before a bounded integration study.

- Commit inspected: e83e327
- Files changed: only research/PHASE_2_10_INDEPENDENT_AUDIT.md (new)
- Test results: 171 pass
- Working tree: clean after report creation
- Pushed: no
