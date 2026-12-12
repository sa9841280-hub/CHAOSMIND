"""Tests for statistics, run records and file output."""

from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

from chaosmind.benchmark.generator import build_benchmark
from chaosmind.evaluation.benchmark_runner import BenchmarkSpec, run_benchmark
from chaosmind.evaluation.metrics import CSV_COLUMNS, record_from_episode
from chaosmind.evaluation.stats import (
    bootstrap_ci,
    mean,
    paired_bootstrap_diff,
    stdev,
    summarise,
)
from chaosmind.experiments.runner import run_episode
from chaosmind.policies import build_policy


class TestBootstrap(unittest.TestCase):
    def test_interval_brackets_the_mean(self):
        values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
        point, lower, upper = bootstrap_ci(values, resamples=2000)
        self.assertAlmostEqual(point, mean(values), places=12)
        self.assertLessEqual(lower, point)
        self.assertGreaterEqual(upper, point)

    def test_interval_narrows_with_more_data(self):
        narrow = bootstrap_ci([1.0, 1.1, 0.9, 1.05, 0.95] * 20, resamples=2000)
        wide = bootstrap_ci([0.0, 2.0, 0.5, 1.5], resamples=2000)
        self.assertLess(narrow[2] - narrow[1], wide[2] - wide[1])

    def test_reproducible_for_a_fixed_seed(self):
        values = [3.0, 1.0, 4.0, 1.0, 5.0]
        self.assertEqual(bootstrap_ci(values), bootstrap_ci(values))

    def test_single_value_has_zero_width(self):
        point, lower, upper = bootstrap_ci([7.0])
        self.assertEqual((point, lower, upper), (7.0, 7.0, 7.0))

    def test_empty_input_is_not_a_crash(self):
        point, _, _ = bootstrap_ci([])
        self.assertNotEqual(point, point)  # NaN

    def test_stdev_of_one_value_is_zero(self):
        self.assertEqual(stdev([1.0]), 0.0)

    def test_summarise_reports_the_fields_it_promises(self):
        result = summarise([1.0, 2.0, 3.0])
        for key in ("n", "mean", "ci_lower", "ci_upper", "stdev", "min", "max"):
            self.assertIn(key, result)


class TestPairedComparison(unittest.TestCase):
    def test_clear_difference_is_detected(self):
        a = [1.0, 1.1, 0.9, 1.2, 0.8, 1.0, 1.05, 0.95]
        b = [2.0, 2.1, 1.9, 2.2, 1.8, 2.0, 2.05, 1.95]
        result = paired_bootstrap_diff(a, b, resamples=2000)
        self.assertLess(result["mean_diff"], 0.0)
        self.assertEqual(result["excludes_zero"], 1.0)
        self.assertEqual(result["win_rate"], 0.0)

    def test_identical_sequences_are_inconclusive(self):
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        result = paired_bootstrap_diff(values, values, resamples=1000)
        self.assertAlmostEqual(result["mean_diff"], 0.0, places=12)
        self.assertEqual(result["excludes_zero"], 0.0)

    def test_win_rate_counts_tasks(self):
        result = paired_bootstrap_diff([2.0, 3.0, 1.0], [1.0, 1.0, 1.0], resamples=500)
        self.assertEqual(result["wins"], 2.0)
        self.assertEqual(result["ties"], 1.0)
        self.assertAlmostEqual(result["win_rate"], 2.0 / 3.0, places=12)

    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            paired_bootstrap_diff([1.0, 2.0], [1.0])


class TestRecordsAndFiles(unittest.TestCase):
    def test_record_holds_the_required_fields(self):
        task = build_benchmark()["dev"][0]
        episode = run_episode(task, build_policy("eig_cost_aware"), 5.0, 0.9, seed=1)
        record = record_from_episode("run-x", task, episode)
        row = record.to_row()
        for column in CSV_COLUMNS:
            self.assertIn(column, row)
        self.assertEqual(record.task_id, task.task_id)
        self.assertIn(record.stop_reason, {"threshold", "budget", "max_steps", "no_experiments", "prior_threshold"})

    def test_results_are_written_and_read_back(self):
        spec = BenchmarkSpec(
            splits=("dev",),
            policies=("random", "eig_cost_aware"),
            budget_levels=("medium",),
            replicates=1,
        )
        with tempfile.TemporaryDirectory() as directory:
            outdir = Path(directory) / "results"
            result = run_benchmark(spec, outdir=outdir, run_id="test-run")
            self.assertTrue((outdir / "runs.csv").exists())
            self.assertTrue((outdir / "summary.json").exists())
            self.assertTrue((outdir / "manifest.json").exists())
            with (outdir / "runs.csv").open(encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), len(result.records))
            self.assertEqual(set(rows[0]), set(CSV_COLUMNS))
            summary = json.loads((outdir / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["meta"]["n_runs"], len(result.records))
            self.assertIn("cells", summary)
            self.assertIn("comparisons", summary)
            self.assertTrue(summary["tasks"])

    def test_failed_runs_are_kept(self):
        from chaosmind.evaluation.metrics import failed_record

        task = build_benchmark()["dev"][0]
        record = failed_record("run-x", task, "random", "low", 1.0, 7, "boom")
        self.assertEqual(record.error, "boom")
        self.assertEqual(record.stop_reason, "error")
        self.assertFalse(record.correct)

    def test_summary_reports_errors_it_saw(self):
        spec = BenchmarkSpec(
            splits=("dev",),
            policies=("random",),
            budget_levels=("low",),
            replicates=1,
        )
        result = run_benchmark(spec)
        self.assertEqual(result.summary["meta"]["n_errors"], 0)


if __name__ == "__main__":
    unittest.main()
