"""Smoke tests for the real-world reference map and selector harness."""

from __future__ import annotations

import json
import os
import unittest

from chaosmind.realworld.reference_map import build_reference_map
from chaosmind.realworld.selector_harness import build_task, run_calibration

# Optional external integration test. Set CHAOSMIND_DEFECTS4J_DIR to a Defects4J
# Lang-63 checkout directory to enable it. The default test suite does not
# require Defects4J and skips this test when the variable is unset or points
# at a missing directory.
DATA = os.environ.get("CHAOSMIND_DEFECTS4J_DIR", "").strip()


@unittest.skipUnless(
    bool(DATA) and os.path.isdir(DATA),
    "optional: set CHAOSMIND_DEFECTS4J_DIR to a Defects4J Lang-63 checkout",
)
class TestReferenceMap(unittest.TestCase):
    def test_reference_map_smoke(self):
        r = build_reference_map(DATA)
        self.assertGreater(r["n_source_classes"], 0)
        self.assertGreater(r["n_test_classes"], 0)
        self.assertGreaterEqual(r["mapping_coverage"], 0.0)
        self.assertLessEqual(r["mapping_coverage"], 1.0)
        self.assertEqual(r["mapped_tests"] + len(r["unmapped_tests"]), r["n_test_classes"])

    def test_selector_harness_smoke(self):
        r = build_reference_map(DATA)
        costs = {"org.apache.commons.lang.time.DurationFormatUtilsTest": 0.5}
        task = build_task("Lang-63", r, costs, "org.apache.commons.lang.time.DurationFormatUtils", seed=1)
        self.assertGreater(len(task.hypotheses), 0)
        self.assertGreater(len(task.tests), 0)
        eps = run_calibration(task, budget_fraction=0.35, seed=0)
        self.assertEqual(len(eps), 5)
        for e in eps:
            self.assertGreaterEqual(e.n_tests, 0)
            self.assertGreaterEqual(e.final_posterior_truth, 0.0)
            self.assertLessEqual(e.final_posterior_truth, 1.0)


if __name__ == "__main__":
    unittest.main()
