"""Uncertainty and abstention logic."""

from __future__ import annotations

from .evidence import EvidenceState


def decide_state(has_dynamic_for_test: bool, comp_in_dynamic: bool,
                has_static_for_test: bool, comp_in_static: bool,
                has_sbfl: bool, sbfl_high: bool) -> EvidenceState:
    # Missing evidence is not negative evidence.
    if has_dynamic_for_test and has_static_for_test:
        if comp_in_dynamic and comp_in_static:
            return EvidenceState.KNOWN_CORRECT
        if (not comp_in_dynamic) and comp_in_static:
            return EvidenceState.KNOWN_INCORRECT
        if comp_in_dynamic and (not comp_in_static):
            # dynamic says yes, static says no -> conflict -> unknown
            return EvidenceState.UNKNOWN
        return EvidenceState.UNKNOWN
    if has_dynamic_for_test and not has_static_for_test:
        if comp_in_dynamic:
            return EvidenceState.INCOMPLETE
        return EvidenceState.UNKNOWN
    if (not has_dynamic_for_test) and has_static_for_test:
        if comp_in_static:
            return EvidenceState.INCOMPLETE
        return EvidenceState.UNKNOWN
    return EvidenceState.UNKNOWN


def should_abstain(state: EvidenceState) -> bool:
    return state in (EvidenceState.UNKNOWN, EvidenceState.INCOMPLETE)
