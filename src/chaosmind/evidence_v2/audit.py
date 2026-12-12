"""Audit trail for evidence and derived states."""

from __future__ import annotations

from typing import Dict, List

from .evidence import EvidenceRecord


class AuditTrail:
    def __init__(self):
        self.records: List[EvidenceRecord] = []
        self.states: Dict = {}

    def add_records(self, records):
        self.records.extend(records)

    def set_states(self, states):
        self.states = dict(states)

    def summary(self) -> dict:
        state_counts = {}
        conflict_count = 0
        for v in self.states.values():
            st = v.get("state") if isinstance(v, dict) else v
            key = getattr(st, "value", str(st))
            state_counts[key] = state_counts.get(key, 0) + 1
            if isinstance(v, dict):
                conflict_count += len(v.get("conflicts", []))
        return {
            "n_records": len(self.records),
            "n_states": len(self.states),
            "sources": sorted(set(r.source_type for r in self.records)),
            "state_counts": state_counts,
            "conflict_count": conflict_count,
        }
