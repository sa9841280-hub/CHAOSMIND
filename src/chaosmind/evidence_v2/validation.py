"""Evidence validation: provenance completeness and contradiction detection."""

from __future__ import annotations

from typing import List, Tuple

from .evidence import EvidenceRecord


def validate_evidence(records: List[EvidenceRecord]) -> Tuple[List[str], List[EvidenceRecord]]:
    issues: List[str] = []
    for r in records:
        if not r.origin:
            issues.append(f"missing origin for {r.subject}->{r.target}")
        if not r.collection_method:
            issues.append(f"missing collection_method for {r.subject}->{r.target}")
        if not r.reproducibility:
            issues.append(f"missing reproducibility for {r.subject}->{r.target}")
    # contradiction detection: same (subject,target) present in static and
    # marked unresolved in another record
    seen = set()
    for r in records:
        key = (r.subject, r.target)
        if key in seen and r.unresolved:
            issues.append(f"conflicting resolved/unresolved for {key}")
        seen.add(key)
    return issues, records
