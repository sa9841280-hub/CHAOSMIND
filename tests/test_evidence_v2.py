import unittest

from chaosmind.evidence_v2 import (
    StaticCollector, DynamicCollector, SBFLCollector,
    fuse, should_abstain, EvidenceState,
)


class TestEvidenceV2(unittest.TestCase):
    def test_known_correct_when_both_agree(self):
        static = StaticCollector().collect({"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": {"A"}})
        states = fuse(static + dynamic)
        self.assertEqual(states[("t1", "A")]["state"], EvidenceState.KNOWN_CORRECT)

    def test_known_incorrect_when_static_only_and_not_executed(self):
        static = StaticCollector().collect({"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": set()})
        states = fuse(static + dynamic)
        self.assertEqual(states[("t1", "A")]["state"], EvidenceState.KNOWN_INCORRECT)

    def test_incomplete_when_dynamic_only(self):
        dynamic = DynamicCollector().collect({"t1": {"A"}})
        states = fuse(dynamic)
        self.assertEqual(states[("t1", "A")]["state"], EvidenceState.INCOMPLETE)

    def test_unknown_when_no_evidence(self):
        states = fuse([])
        self.assertEqual(states, {})

    def test_missing_not_negative(self):
        # no dynamic record for component B does not mark it incorrect absent
        # static evidence only -> incomplete, not known_incorrect
        static = StaticCollector().collect({"t1": {"B"}})
        states = fuse(static)
        self.assertEqual(states[("t1", "B")]["state"], EvidenceState.INCOMPLETE)

    def test_structural_completeness_not_correctness(self):
        # static lists A but dynamic shows A not executed -> known incorrect,
        # not known correct
        static = StaticCollector().collect({"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": set()})
        states = fuse(static + dynamic)
        self.assertNotEqual(states[("t1", "A")]["state"], EvidenceState.KNOWN_CORRECT)

    def test_conflict_detected(self):
        static = StaticCollector().collect({"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": {"B"}})
        states = fuse(static + dynamic)
        # A: static yes, dynamic no (test has dyn data) -> known incorrect
        self.assertEqual(states[("t1", "A")]["state"], EvidenceState.KNOWN_INCORRECT)
        # B: dynamic yes, static no -> unknown conflict
        self.assertEqual(states[("t1", "B")]["state"], EvidenceState.UNKNOWN)
        self.assertIn("dynamic_vs_static", states[("t1", "B")]["conflicts"])

    def test_sbfl_misleading_high_score_does_not_override(self):
        static = StaticCollector().collect({"t1": {"A"}})
        dynamic = DynamicCollector().collect({"t1": set()})
        sbfl = SBFLCollector().collect({"t1"}, {"t1"}, {"A": {"t1"}})
        states = fuse(static + dynamic + sbfl)
        # A not executed -> known incorrect, sbfl high score must not flip it
        self.assertEqual(states[("t1", "A")]["state"], EvidenceState.KNOWN_INCORRECT)

    def test_abstain_on_unknown(self):
        self.assertTrue(should_abstain(EvidenceState.UNKNOWN))
        self.assertTrue(should_abstain(EvidenceState.INCOMPLETE))
        self.assertFalse(should_abstain(EvidenceState.KNOWN_CORRECT))

    def test_ten_adversarial_cases(self):
        # 1 missing
        st = StaticCollector().collect({})
        dy = DynamicCollector().collect({"t1": {"A"}})
        s = fuse(st + dy)
        self.assertEqual(s[("t1", "A")]["state"], EvidenceState.INCOMPLETE)
        # 2 incorrect (edge moved)
        st = StaticCollector().collect({"t1": {"B"}})
        dy = DynamicCollector().collect({"t1": {"A"}})
        s = fuse(st + dy)
        self.assertEqual(s[("t1", "B")]["state"], EvidenceState.KNOWN_INCORRECT)
        # 3 swapped
        st = StaticCollector().collect({"t1": {"B"}, "t2": {"A"}})
        dy = DynamicCollector().collect({"t1": {"A"}, "t2": {"B"}})
        s = fuse(st + dy)
        self.assertEqual(s[("t1", "A")]["state"], EvidenceState.UNKNOWN)
        # 4 incomplete graph (half tests dropped) -> remaining unknown/incomplete
        dy = DynamicCollector().collect({"t1": {"A"}})
        s = fuse(dy)
        self.assertEqual(s[("t1", "A")]["state"], EvidenceState.INCOMPLETE)
        # 5 ambiguous
        st = StaticCollector().collect({"t1": {"A", "B", "C"}})
        dy = DynamicCollector().collect({"t1": {"A"}})
        s = fuse(st + dy)
        self.assertEqual(s[("t1", "A")]["state"], EvidenceState.KNOWN_CORRECT)
        self.assertEqual(s[("t1", "B")]["state"], EvidenceState.KNOWN_INCORRECT)
        # 6 indirect (inferred edge)
        st = StaticCollector().collect({}, inferred={"t1": {"A"}})
        dy = DynamicCollector().collect({"t1": {"A"}})
        s = fuse(st + dy)
        # inferred static + dynamic present -> static_by_test has A? inferred
        # recorded as static source_type, so has_static True, comp_in_static True
        self.assertEqual(s[("t1", "A")]["state"], EvidenceState.KNOWN_CORRECT)
        # 7 multiple possible causes (two components executed)
        dy = DynamicCollector().collect({"t1": {"A", "B"}})
        st = StaticCollector().collect({"t1": {"A", "B"}})
        s = fuse(st + dy)
        self.assertEqual(s[("t1", "A")]["state"], EvidenceState.KNOWN_CORRECT)
        self.assertEqual(s[("t1", "B")]["state"], EvidenceState.KNOWN_CORRECT)
        # 8 contradictory evidence
        st = StaticCollector().collect({"t1": {"A"}})
        dy = DynamicCollector().collect({"t1": {"B"}})
        s = fuse(st + dy)
        self.assertIn("dynamic_vs_static", s[("t1", "B")]["conflicts"])
        # 9 misleading high score
        st = StaticCollector().collect({"t1": {"A"}})
        dy = DynamicCollector().collect({"t1": set()})
        sbfl = SBFLCollector().collect({"t1"}, {"t1"}, {"A": {"t1"}})
        s = fuse(st + dy + sbfl)
        self.assertEqual(s[("t1", "A")]["state"], EvidenceState.KNOWN_INCORRECT)
        # 10 unknown (no records)
        s = fuse([])
        self.assertEqual(s, {})


if __name__ == "__main__":
    unittest.main()
