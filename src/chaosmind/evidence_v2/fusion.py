"""Fuse evidence records into per (test, component) states."""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Set, Tuple

from .evidence import EvidenceRecord, EvidenceState
from .uncertainty import decide_state


def _coverage_complete(records_for_test) -> bool:
    return any(r.raw.get("coverage_complete") for r in records_for_test)


def fuse(records: List[EvidenceRecord],
         sbfl_high_threshold: float = 0.5) -> Dict[Tuple[str, str], dict]:
    dyn_by_test: Dict[str, Set[str]] = defaultdict(set)
    direct_static_by_test: Dict[str, Set[str]] = defaultdict(set)
    inferred_static_by_test: Dict[str, Set[str]] = defaultdict(set)
    has_dyn: Set[str] = set()
    has_direct_static: Set[str] = set()
    has_inferred_static: Set[str] = set()
    coverage_complete: Set[str] = set()
    sbfl_high: Dict[Tuple[str, str], bool] = {}
    for r in records:
        if r.source_type == "dynamic":
            has_dyn.add(r.subject)
            if r.target is not None:
                dyn_by_test[r.subject].add(r.target)
            if r.raw.get("coverage_complete"):
                coverage_complete.add(r.subject)
        elif r.source_type == "static":
            if r.direct:
                has_direct_static.add(r.subject)
                if r.target is not None:
                    direct_static_by_test[r.subject].add(r.target)
            else:
                has_inferred_static.add(r.subject)
                if r.target is not None:
                    inferred_static_by_test[r.subject].add(r.target)
        elif r.source_type == "sbfl":
            susp = r.suspiciousness if r.suspiciousness != 0.0 else r.weight
            if r.target is not None and susp >= sbfl_high_threshold:
                sbfl_high[(r.subject, r.target)] = True

    pairs: Set[Tuple[str, str]] = set()
    for r in records:
        if r.target is not None:
            pairs.add((r.subject, r.target))

    out: Dict[Tuple[str, str], dict] = {}
    for (t, c) in pairs:
        hd = t in has_dyn
        hs_direct = t in has_direct_static
        hs_inferred = t in has_inferred_static
        cd = c in dyn_by_test.get(t, set())
        cs_direct = c in direct_static_by_test.get(t, set())
        cs_inferred = c in inferred_static_by_test.get(t, set())
        cc = t in coverage_complete
        sh = sbfl_high.get((t, c), False)
        state = decide_state(
            has_dynamic_for_test=hd,
            comp_in_dynamic=cd,
            has_direct_static_for_test=hs_direct,
            comp_in_direct_static=cs_direct,
            has_inferred_static_for_test=hs_inferred,
            comp_in_inferred_static=cs_inferred,
            coverage_complete=cc,
            has_sbfl=(t, c) in sbfl_high,
            sbfl_high=sh,
        )
        conflicts = []
        if hd and (hs_direct or hs_inferred) and (cd != (cs_direct or cs_inferred)):
            conflicts.append("dynamic_vs_static")
        if sh and hd and not cd:
            conflicts.append("sbfl_high_without_coverage")
        out[(t, c)] = {
            "state": state,
            "conflicts": conflicts,
            "has_dynamic": hd,
            "has_direct_static": hs_direct,
            "has_inferred_static": hs_inferred,
            "coverage_complete": cc,
            "sbfl_high": sh,
        }
    return out


def unmeasured_tests(records: List[EvidenceRecord]) -> List[str]:
    measured = set()
    for r in records:
        if r.source_type == "dynamic":
            measured.add(r.subject)
    all_tests = set(r.subject for r in records)
    return sorted(all_tests - measured)
