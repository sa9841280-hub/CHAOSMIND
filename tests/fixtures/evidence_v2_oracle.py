"""Independent oracle for evidence layer V2 adversarial tests.

This module is test-only. Production code under src/ must never import it.
Expected states are defined from evidence semantics, not from the
implementation's internal ladder.
"""

from chaosmind.evidence_v2.evidence import EvidenceState

# case name -> {(test, comp): EvidenceState}
ORACLE = {
    "missing": {("t1", "A"): EvidenceState.INCOMPLETE},
    "incorrect": {("t1", "B"): EvidenceState.KNOWN_INCORRECT},
    "swapped": {("t1", "A"): EvidenceState.UNKNOWN},
    "incomplete_graph": {("t1", "A"): EvidenceState.INCOMPLETE},
    "ambiguous": {("t1", "A"): EvidenceState.KNOWN_CORRECT,
                  ("t1", "B"): EvidenceState.KNOWN_INCORRECT},
    "indirect": {("t1", "A"): EvidenceState.INCOMPLETE},
    "multiple_causes": {("t1", "A"): EvidenceState.KNOWN_CORRECT,
                        ("t1", "B"): EvidenceState.KNOWN_CORRECT},
    "contradictory": {("t1", "B"): EvidenceState.UNKNOWN},
    "misleading_score": {("t1", "A"): EvidenceState.KNOWN_INCORRECT},
    "unknown": {},
}
