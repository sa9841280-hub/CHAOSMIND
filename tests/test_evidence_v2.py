import os
import unittest

from chaosmind.evidence_v2 import (
    StaticCollector, DynamicCollector, SBFLCollector,
    fuse, unmeasured_tests, should_abstain, EvidenceState,
    validate_evidence, detect_contradictions, deduplicate_records,
    AuditTrail,
)
from tests.fixtures import evidence_v2_oracle as oracle


class TestEvidenceV2(unittest.TestCase):
    # --- basic states ---

    def test_known_correct_when_both_agree(self):
        static = StaticCollector().collect({"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": {"A"}},
                                            coverage_complete={"t1"})
        states = fuse(static + dynamic)
        self.assertEqual(states[("t1", "A")]["state"], EvidenceState.KNOWN_CORRECT)

    def test_known_incorrect_requires_verified_coverage(self):
        static = StaticCollector().collect({"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": set()},
                                            coverage_complete={"t1"})
        states = fuse(static + dynamic)
        self.assertEqual(states[("t1", "A")]["state"], EvidenceState.KNOWN_INCORRECT)

    def test_not_known_incorrect_without_verified_coverage(self):
        # same data but coverage not verified complete -> must not be
        # known_incorrect
        static = StaticCollector().collect({"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": set()})
        states = fuse(static + dynamic)
        self.assertNotEqual(states[("t1", "A")]["state"],
                            EvidenceState.KNOWN_INCORRECT)

    def test_incomplete_when_dynamic_only(self):
        dynamic = DynamicCollector().collect({"t1": {"A"}})
        states = fuse(dynamic)
        self.assertEqual(states[("t1", "A")]["state"], EvidenceState.INCOMPLETE)

    def test_unknown_when_no_evidence(self):
        states = fuse([])
        self.assertEqual(states, {})

    def test_missing_not_negative(self):
        static = StaticCollector().collect({"t1": {"B"}})
        states = fuse(static)
        self.assertEqual(states[("t1", "B")]["state"], EvidenceState.INCOMPLETE)

    def test_structural_completeness_not_correctness(self):
        static = StaticCollector().collect({"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": set()},
                                            coverage_complete={"t1"})
        states = fuse(static + dynamic)
        self.assertNotEqual(states[("t1", "A")]["state"],
                            EvidenceState.KNOWN_CORRECT)

    def test_conflict_detected(self):
        static = StaticCollector().collect({"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": {"B"}},
                                            coverage_complete={"t1"})
        states = fuse(static + dynamic)
        self.assertEqual(states[("t1", "A")]["state"],
                         EvidenceState.KNOWN_INCORRECT)
        self.assertEqual(states[("t1", "B")]["state"], EvidenceState.UNKNOWN)
        self.assertIn("dynamic_vs_static", states[("t1", "B")]["conflicts"])

    def test_sbfl_misleading_high_score_does_not_override(self):
        static = StaticCollector().collect({"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": set()},
                                            coverage_complete={"t1"})
        sbfl = SBFLCollector().collect({"t1"}, {"t1"}, {"A": {"t1"}})
        states = fuse(static + dynamic + sbfl)
        self.assertEqual(states[("t1", "A")]["state"],
                         EvidenceState.KNOWN_INCORRECT)

    def test_abstain_on_unknown(self):
        self.assertTrue(should_abstain(EvidenceState.UNKNOWN))
        self.assertTrue(should_abstain(EvidenceState.INCOMPLETE))
        self.assertFalse(should_abstain(EvidenceState.KNOWN_CORRECT))

    # --- direct vs inferred (B3) ---

    def test_inferred_edge_cannot_produce_known_correct(self):
        static = StaticCollector().collect({}, inferred={"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": {"A"}},
                                            coverage_complete={"t1"})
        states = fuse(static + dynamic)
        self.assertNotEqual(states[("t1", "A")]["state"],
                            EvidenceState.KNOWN_CORRECT)
        self.assertEqual(states[("t1", "A")]["state"], EvidenceState.INCOMPLETE)

    def test_inferred_edge_cannot_produce_known_incorrect(self):
        static = StaticCollector().collect({}, inferred={"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": set()},
                                            coverage_complete={"t1"})
        states = fuse(static + dynamic)
        self.assertNotEqual(states[("t1", "A")]["state"],
                            EvidenceState.KNOWN_INCORRECT)

    # --- SBFL correlation (B6) ---

    def test_sbfl_never_independent_confirmation(self):
        static = StaticCollector().collect({"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": {"A"}},
                                            coverage_complete={"t1"})
        sbfl = SBFLCollector().collect({"t1"}, {"t1"}, {"A": {"t1"}})
        states_without = fuse(static + dynamic)
        states_with = fuse(static + dynamic + sbfl)
        self.assertEqual(states_without[("t1", "A")]["state"],
                         states_with[("t1", "A")]["state"])

    def test_sbfl_alone_never_changes_state(self):
        sbfl = SBFLCollector().collect({"t1"}, {"t1"}, {"A": {"t1"}})
        states = fuse(sbfl)
        # SBFL alone provides no execution/reachability evidence -> unknown
        self.assertEqual(states[("t1", "A")]["state"], EvidenceState.UNKNOWN)

    # --- correlation metadata (B6) ---

    def test_sbfl_correlated_with_field(self):
        sbfl = SBFLCollector().collect({"t1"}, {"t1"}, {"A": {"t1"}})
        self.assertTrue(all(r.correlated_with == "dynamic_coverage"
                            for r in sbfl))

    # --- uncalibrated (B5) ---

    def test_sbfl_weight_is_suspiciousness_not_probability(self):
        sbfl = SBFLCollector().collect({"t1"}, {"t1"}, {"A": {"t1"}})
        for r in sbfl:
            self.assertEqual(r.suspiciousness, r.weight)
            self.assertLessEqual(r.suspiciousness, 1.0)

    def test_sbfl_threshold_boundary(self):
        static = StaticCollector().collect({"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": set()},
                                            coverage_complete={"t1"})
        sbfl = SBFLCollector().collect({"t1"}, {"t1"}, {"A": {"t1"}})
        # high threshold -> sbfl not high; state still known_incorrect
        states = fuse(static + dynamic + sbfl, sbfl_high_threshold=1.1)
        self.assertEqual(states[("t1", "A")]["state"],
                         EvidenceState.KNOWN_INCORRECT)

    # --- contradiction detection (B4) ---

    def test_detect_contradictions_static_vs_dynamic(self):
        static = StaticCollector().collect({"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": {"B"}},
                                            coverage_complete={"t1"})
        cs = detect_contradictions(static + dynamic)
        self.assertIn(("t1", "B", "dynamic_vs_static"), cs)

    def test_detect_contradictions_sbfl_without_coverage(self):
        static = StaticCollector().collect({"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": set()},
                                            coverage_complete={"t1"})
        sbfl = SBFLCollector().collect({"t1"}, {"t1"}, {"A": {"t1"}})
        cs = detect_contradictions(static + dynamic + sbfl)
        self.assertIn(("t1", "A", "sbfl_high_without_coverage"), cs)

    # --- validation (B4, R5, R6) ---

    def test_validate_missing_reproducibility(self):
        r = StaticCollector().collect({"t1": {"A"}})[0]
        r.reproducibility = ""
        issues, _ = validate_evidence([r])
        self.assertTrue(any("reproducibility" in i for i in issues))

    def test_validate_sbfl_missing_limitations(self):
        r = SBFLCollector().collect({"t1"}, {"t1"}, {"A": {"t1"}})[0]
        r.known_limitations = []
        issues, _ = validate_evidence([r])
        self.assertTrue(any("known_limitations" in i for i in issues))

    def test_validate_duplicates(self):
        r = StaticCollector().collect({"t1": {"A"}})[0]
        issues, _ = validate_evidence([r, r])
        self.assertTrue(any("duplicate" in i for i in issues))

    def test_deduplicate_records(self):
        r = StaticCollector().collect({"t1": {"A"}})[0]
        out = deduplicate_records([r, r])
        self.assertEqual(len(out), 1)

    # --- unmeasured tests (R3) ---

    def test_unmeasured_tests(self):
        static = StaticCollector().collect({"t1": {"A"}, "t2": {"B"}})
        dynamic = DynamicCollector().collect({"t1": {"A"}})
        self.assertEqual(unmeasured_tests(static + dynamic), ["t2"])

    # --- audit trail (R4) ---

    def test_audit_summary_counts(self):
        static = StaticCollector().collect({"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": set()},
                                            coverage_complete={"t1"})
        states = fuse(static + dynamic)
        at = AuditTrail()
        at.add_records(static + dynamic)
        at.set_states(states)
        s = at.summary()
        self.assertIn("state_counts", s)
        self.assertIn("conflict_count", s)
        self.assertEqual(s["n_states"], 1)

    # --- oracle isolation ---

    def test_oracle_not_imported_by_production(self):
        base = os.path.join(os.path.dirname(__file__), "..", "src",
                            "chaosmind", "evidence_v2")
        for fn in os.listdir(base):
            if not fn.endswith(".py"):
                continue
            path = os.path.join(base, fn)
            with open(path) as f:
                content = f.read()
            self.assertNotIn("evidence_v2_oracle", content,
                             msg=f"oracle imported in {fn}")

    # --- ten adversarial cases via independent oracle ---

    def test_ten_adversarial_cases(self):
        cases = {
            "missing": (
                StaticCollector().collect({}),
                DynamicCollector().collect({"t1": {"A"}}),
            ),
            "incorrect": (
                StaticCollector().collect({"t1": {"B"}}),
                DynamicCollector().collect({"t1": {"A"}},
                                          coverage_complete={"t1"}),
            ),
            "swapped": (
                StaticCollector().collect({"t1": {"B"}, "t2": {"A"}}),
                DynamicCollector().collect({"t1": {"A"}, "t2": {"B"}},
                                          coverage_complete={"t1", "t2"}),
            ),
            "incomplete_graph": (
                None,
                DynamicCollector().collect({"t1": {"A"}}),
            ),
            "ambiguous": (
                StaticCollector().collect({"t1": {"A", "B", "C"}}),
                DynamicCollector().collect({"t1": {"A"}},
                                          coverage_complete={"t1"}),
            ),
            "indirect": (
                StaticCollector().collect({}, inferred={"t1": {"A"}}),
                DynamicCollector().collect({"t1": {"A"}}),
            ),
            "multiple_causes": (
                StaticCollector().collect({"t1": {"A", "B"}}),
                DynamicCollector().collect({"t1": {"A", "B"}},
                                          coverage_complete={"t1"}),
            ),
            "contradictory": (
                StaticCollector().collect({"t1": {"A"}}),
                DynamicCollector().collect({"t1": {"B"}},
                                          coverage_complete={"t1"}),
            ),
            "misleading_score": (
                StaticCollector().collect({"t1": {"A"}}),
                DynamicCollector().collect({"t1": set()},
                                          coverage_complete={"t1"}),
            ),
        }
        for name, (st, dy) in cases.items():
            records = []
            if st is not None:
                records += st
            records += dy
            # add sbfl for misleading case
            if name == "misleading_score":
                sbfl = SBFLCollector().collect({"t1"}, {"t1"}, {"A": {"t1"}})
                records += sbfl
            states = fuse(records)
            expected = oracle.ORACLE[name]
            for (t, c), exp in expected.items():
                self.assertEqual(
                    states[(t, c)]["state"], exp,
                    msg=f"case {name} ({t},{c})")
        # unknown case: no records
        self.assertEqual(fuse([]), {})

    # --- property checks ---

    def test_property_missing_never_known_correct(self):
        # no static, dynamic present -> never known_correct
        dynamic = DynamicCollector().collect({"t1": {"A"}})
        states = fuse(dynamic)
        self.assertNotEqual(states[("t1", "A")]["state"],
                            EvidenceState.KNOWN_CORRECT)

    def test_property_static_only_never_known_correct(self):
        static = StaticCollector().collect({"t1": {"A"}})
        states = fuse(static)
        self.assertNotEqual(states[("t1", "A")]["state"],
                            EvidenceState.KNOWN_CORRECT)

    # --- SBFL boundary (R2) ---

    def test_sbfl_empty_all_tests(self):
        sbfl = SBFLCollector().collect(set(), set(), {"A": {"t1"}})
        # a=0,b=0,c=0,d=0 -> denom fallback 1.0 -> score 0.0
        for r in sbfl:
            self.assertEqual(r.suspiciousness, 0.0)

    def test_sbfl_zero_failed(self):
        sbfl = SBFLCollector().collect(set(), {"t1"}, {"A": {"t1"}})
        for r in sbfl:
            self.assertEqual(r.suspiciousness, 0.0)

    # --- collection failures (R1) ---

    def test_collection_failures_produce_sentinel(self):
        dynamic = DynamicCollector().collect({}, collection_failures=["t1"])
        self.assertEqual(len(dynamic), 1)
        self.assertTrue(dynamic[0].unresolved)

    # --- SBFL threshold boundary already covered; check high flag false ---

    def test_sbfl_high_flag_false_when_low(self):
        sbfl = SBFLCollector().collect(set(), {"t1", "t2"},
                                       {"A": {"t1", "t2"}})
        # a=0 -> score 0.0, not high
        states = fuse(sbfl)
        for v in states.values():
            self.assertFalse(v["sbfl_high"])


if __name__ == "__main__":
    unittest.main()
