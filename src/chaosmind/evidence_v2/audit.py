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
        return {
            "n_records": len(self.records),
            "n_states": len(self.states),
            "sources": sorted(set(r.source_type for r in self.records)),
        }
