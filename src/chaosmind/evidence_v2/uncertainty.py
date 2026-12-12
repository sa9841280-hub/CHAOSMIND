"""Uncertainty and abstention logic."""

from __future__ import annotations

from .evidence import EvidenceState


def decide_state(has_dynamic_for_test: bool, comp_in_dynamic: bool,
                has_direct_static_for_test: bool, comp_in_direct_static: bool,
                has_inferred_static_for_test: bool, comp_in_inferred_static: bool,
                coverage_complete: bool,
                has_sbfl: bool, sbfl_high: bool) -> EvidenceState:
    # Missing evidence is not negative evidence.
    has_static = has_direct_static_for_test or has_inferred_static_for_test
    comp_in_static = comp_in_direct_static or comp_in_inferred_static
    if has_dynamic_for_test and has_static:
        if comp_in_dynamic and comp_in_direct_static:
            return EvidenceState.KNOWN_CORRECT
        if comp_in_dynamic and (not comp_in_direct_static) and comp_in_inferred_static:
            return EvidenceState.INCOMPLETE
        if comp_in_dynamic and not comp_in_static:
            return EvidenceState.UNKNOWN
        if (not comp_in_dynamic) and comp_in_direct_static:
            if coverage_complete:
                return EvidenceState.KNOWN_INCORRECT
            return EvidenceState.INCOMPLETE
        if (not comp_in_dynamic) and (not comp_in_direct_static) and comp_in_inferred_static:
            return EvidenceState.INCOMPLETE
        return EvidenceState.UNKNOWN
    if has_dynamic_for_test and not has_static:
        if comp_in_dynamic:
            return EvidenceState.INCOMPLETE
        return EvidenceState.UNKNOWN
    if (not has_dynamic_for_test) and has_static:
        if comp_in_direct_static or comp_in_inferred_static:
            return EvidenceState.INCOMPLETE
        return EvidenceState.UNKNOWN
    return EvidenceState.UNKNOWN


def should_abstain(state: EvidenceState) -> bool:
    return state in (EvidenceState.UNKNOWN, EvidenceState.INCOMPLETE)
