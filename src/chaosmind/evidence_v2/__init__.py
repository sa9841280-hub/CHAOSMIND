"""Diagnostic evidence layer v2 (Phase 2.9 minimal prototype).

A separate, minimal evidence model. It does not modify the failed name-based
model in chaosmind.realworld.
"""

from .evidence import EvidenceRecord, EvidenceState, Provenance
from .collection import StaticCollector, DynamicCollector, SBFLCollector
from .validation import validate_evidence, detect_contradictions, deduplicate_records
from .fusion import fuse, unmeasured_tests
from .uncertainty import decide_state, should_abstain
from .audit import AuditTrail

__all__ = [
    "EvidenceRecord", "EvidenceState", "Provenance",
    "StaticCollector", "DynamicCollector", "SBFLCollector",
    "validate_evidence", "detect_contradictions", "deduplicate_records",
    "fuse", "unmeasured_tests", "decide_state", "should_abstain",
    "AuditTrail",
]
