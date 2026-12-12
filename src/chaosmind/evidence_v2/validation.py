"""Evidence validation: provenance completeness, contradiction detection,
deduplication."""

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
        if r.source_type == "sbfl" and not r.known_limitations:
            issues.append(f"sbfl missing known_limitations for {r.subject}->{r.target}")
    # contradiction: same (subject,target) present as resolved and unresolved
    seen = set()
    for r in records:
        key = (r.subject, r.target)
        if key in seen and r.unresolved:
            issues.append(f"conflicting resolved/unresolved for {key}")
        seen.add(key)
    # duplicates
    keys = [(r.source_type, r.subject, r.target, r.collection_method) for r in records]
    if len(keys) != len(set(keys)):
        issues.append("duplicate evidence records detected")
    return issues, records


def detect_contradictions(records: List[EvidenceRecord]) -> List[Tuple[str, str, str]]:
    """Return (subject, target, conflict_type) for cross-source contradictions."""
    out: List[Tuple[str, str, str]] = []
    # group by (subject, target)
    by_pair: dict = {}
    for r in records:
        if r.target is None:
            continue
        by_pair.setdefault((r.subject, r.target), []).append(r)
    # per test, know which components each source covers
    dyn_by_test: dict = {}
    has_dyn: set = set()
    static_by_test: dict = {}
    sbfl_high: set = set()
    for r in records:
        if r.source_type == "dynamic":
            has_dyn.add(r.subject)
            if r.target is not None:
                dyn_by_test.setdefault(r.subject, set()).add(r.target)
        elif r.source_type == "static":
            if r.target is not None:
                static_by_test.setdefault(r.subject, set()).add(r.target)
        elif r.source_type == "sbfl":
            susp = r.suspiciousness if r.suspiciousness != 0.0 else r.weight
            if r.target is not None and susp >= 0.5:
                sbfl_high.add((r.subject, r.target))
    for (t, c) in by_pair:
        test_has_dyn = t in has_dyn
        has_static = t in static_by_test
        in_dyn = c in dyn_by_test.get(t, set())
        in_static = c in static_by_test.get(t, set())
        if test_has_dyn and has_static and (in_dyn != in_static):
            out.append((t, c, "dynamic_vs_static"))
        if (t, c) in sbfl_high and test_has_dyn and not in_dyn:
            out.append((t, c, "sbfl_high_without_coverage"))
    return out


def deduplicate_records(records: List[EvidenceRecord]) -> List[EvidenceRecord]:
    seen = set()
    out = []
    for r in records:
        key = (r.source_type, r.subject, r.target, r.collection_method)
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
    return out
