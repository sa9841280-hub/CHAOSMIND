"""Fuse evidence records into per (test, component) states."""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Set, Tuple

from .evidence import EvidenceRecord, EvidenceState
from .uncertainty import decide_state


def fuse(records: List[EvidenceRecord],
         sbfl_high_threshold: float = 0.5) -> Dict[Tuple[str, str], dict]:
    # group records by (subject, target), tracking which sources have data
    # per test
    dyn_by_test: Dict[str, Set[str]] = defaultdict(set)
    static_by_test: Dict[str, Set[str]] = defaultdict(set)
    has_dyn: Set[str] = set()
    has_static: Set[str] = set()
    sbfl_high: Dict[Tuple[str, str], bool] = {}
    for r in records:
        if r.source_type == "dynamic":
            has_dyn.add(r.subject)
            if r.target is not None:
                dyn_by_test[r.subject].add(r.target)
        elif r.source_type == "static":
            has_static.add(r.subject)
            if r.target is not None:
                static_by_test[r.subject].add(r.target)
        elif r.source_type == "sbfl":
            if r.target is not None and r.weight >= sbfl_high_threshold:
                sbfl_high[(r.subject, r.target)] = True

    # candidate pairs = union of all (test, target) seen
    pairs: Set[Tuple[str, str]] = set()
    for r in records:
        if r.target is not None:
            pairs.add((r.subject, r.target))

    out: Dict[Tuple[str, str], dict] = {}
    for (t, c) in pairs:
        hd = t in has_dyn
        hs = t in has_static
        cd = c in dyn_by_test.get(t, set())
        cs = c in static_by_test.get(t, set())
        sh = sbfl_high.get((t, c), False)
        state = decide_state(hd, cd, hs, cs, (t, c) in sbfl_high, sh)
        conflicts = []
        if hd and hs and (cd != cs):
            conflicts.append("dynamic_vs_static")
        if sh and hd and not cd:
            conflicts.append("sbfl_high_without_coverage")
        out[(t, c)] = {
            "state": state,
            "conflicts": conflicts,
            "has_dynamic": hd,
            "has_static": hs,
            "sbfl_high": sh,
        }
    return out
