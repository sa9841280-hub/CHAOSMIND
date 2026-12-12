"""Evidence collectors: static, dynamic, SBFL."""

from __future__ import annotations

from typing import Dict, List, Set

from .evidence import EvidenceRecord


class StaticCollector:
    """Typed static dependency edges. Direct vs inferred is recorded."""

    def collect(self, edges: Dict[str, Set[str]],
                inferred: Dict[str, Set[str]] = None,
                unresolved: List[str] = None) -> List[EvidenceRecord]:
        inferred = inferred or {}
        unresolved = unresolved or []
        out: List[EvidenceRecord] = []
        for test, comps in edges.items():
            for c in comps:
                out.append(EvidenceRecord(
                    source_type="static",
                    origin="static_dependency",
                    subject=test,
                    target=c,
                    collection_method="typed_edge_list",
                    direct=True,
                    known_limitations=["may be incomplete; reflection/dynamic dispatch not resolved"],
                    reproducibility="deterministic given input",
                    raw={"edge": "direct"},
                ))
        for test, comps in inferred.items():
            for c in comps:
                out.append(EvidenceRecord(
                    source_type="static",
                    origin="static_dependency",
                    subject=test,
                    target=c,
                    collection_method="inferred_edge",
                    direct=False,
                    known_limitations=["inferred; not an observed call"],
                    reproducibility="deterministic given input",
                    raw={"edge": "inferred"},
                ))
        for u in unresolved:
            out.append(EvidenceRecord(
                source_type="static",
                origin="static_dependency",
                subject=u,
                target=None,
                collection_method="unresolved",
                direct=False,
                known_limitations=["relationship could not be resolved"],
                reproducibility="deterministic given input",
                unresolved=True,
                raw={"unresolved": True},
            ))
        return out


class DynamicCollector:
    """Observed coverage: components executed by each test."""

    def collect(self, coverage: Dict[str, Set[str]],
                collection_failures: List[str] = None,
                coverage_complete: set = None) -> List[EvidenceRecord]:
        collection_failures = collection_failures or []
        coverage_complete = coverage_complete or set()
        out: List[EvidenceRecord] = []
        for test, comps in coverage.items():
            if not comps:
                out.append(EvidenceRecord(
                    source_type="dynamic",
                    origin="dynamic_coverage",
                    subject=test,
                    target=None,
                    collection_method="observed_execution",
                    direct=True,
                    known_limitations=["requires runnable tests and instrumentation"],
                    reproducibility="deterministic given run",
                    raw={"observed": True, "empty": True,
                         "coverage_complete": test in coverage_complete},
                ))
                continue
            for c in comps:
                out.append(EvidenceRecord(
                    source_type="dynamic",
                    origin="dynamic_coverage",
                    subject=test,
                    target=c,
                    collection_method="observed_execution",
                    direct=True,
                    known_limitations=["requires runnable tests and instrumentation"],
                    reproducibility="deterministic given run",
                    raw={"observed": True,
                         "coverage_complete": test in coverage_complete},
                ))
        for t in collection_failures:
            out.append(EvidenceRecord(
                source_type="dynamic",
                origin="dynamic_coverage",
                subject=t,
                target=None,
                collection_method="collection_failure",
                direct=False,
                known_limitations=["coverage not collected"],
                reproducibility="n/a",
                unresolved=True,
                raw={"failure": True},
            ))
        return out


class SBFLCollector:
    """Spectrum-based fault localization (Ochiai). Ranking only, not causality."""

    def collect(self, failed_tests: Set[str], all_tests: Set[str],
                component_tests: Dict[str, Set[str]]) -> List[EvidenceRecord]:
        # component_tests: component -> set of tests that execute it
        out: List[EvidenceRecord] = []
        n_fail = len(failed_tests)
        for comp, tests in component_tests.items():
            a = len(tests & failed_tests)          # failed & cover
            b = len(tests & (all_tests - failed_tests))  # passed & cover
            c = n_fail - a
            d = (len(all_tests) - n_fail) - b
            denom = ((a + b) * (a + c)) ** 0.5 if (a + b) * (a + c) > 0 else 1.0
            score = a / denom if denom else 0.0
            # emit one record per test that covers the component, carrying score
            for t in tests:
                out.append(EvidenceRecord(
                    source_type="sbfl",
                    origin="spectrum",
                    subject=t,
                    target=comp,
                    collection_method="ochiai",
                    direct=False,
                    known_limitations=["ranking, not causality; needs pass/fail outcomes"],
                    reproducibility="deterministic given outcomes",
                    weight=score,
                    suspiciousness=score,
                    correlated_with="dynamic_coverage",
                    raw={"ochiai": score, "a": a, "b": b, "c": c, "d": d},
                ))
        return out
