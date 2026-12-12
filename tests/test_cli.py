"""Tests for the command-line interface."""

from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from chaosmind.cli import main
from chaosmind.evaluation.benchmark_runner import BenchmarkSpec, run_benchmark


def run_cli(argv):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer), contextlib.redirect_stderr(buffer):
        code = main(argv)
    return code, buffer.getvalue()


class TestCliCommands(unittest.TestCase):
    def test_list_tasks(self):
        code, output = run_cli(["list-tasks", "--splits", "dev"])
        self.assertEqual(code, 0)
        self.assertIn("dev-easy-00", output)
        self.assertIn("24 tasks", output)

    def test_list_tasks_as_json(self):
        code, output = run_cli(["list-tasks", "--splits", "eval", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(output)
        self.assertEqual(len(payload), 24)
        self.assertEqual(payload[0]["split"], "eval")

    def test_run_task(self):
        code, output = run_cli(["run-task", "--task", "dev-easy-00", "--budget-level", "medium"])
        self.assertEqual(code, 0)
        for policy in ("random", "scripted", "greedy_fix", "eig_cost_blind", "eig_cost_aware", "falsification"):
            self.assertIn(policy, output)

    def test_run_task_with_one_policy(self):
        code, output = run_cli(["run-task", "--task", "dev-easy-00", "--policy", "random"])
        self.assertEqual(code, 0)
        self.assertIn("random", output)
        self.assertNotIn("falsification", output)

    def test_unknown_task_returns_an_error_code(self):
        code, output = run_cli(["run-task", "--task", "no-such-task"])
        self.assertEqual(code, 2)
        self.assertIn("unknown task", output)

    def test_report_from_saved_results(self):
        spec = BenchmarkSpec(
            splits=("dev",),
            policies=("random", "eig_cost_aware"),
            budget_levels=("medium",),
            replicates=1,
        )
        with tempfile.TemporaryDirectory() as directory:
            outdir = Path(directory) / "run-test"
            run_benchmark(spec, outdir=outdir, run_id="run-test")
            report_path = Path(directory) / "report.md"
            code, output = run_cli(["report", "--results", str(outdir), "--out", str(report_path)])
            self.assertEqual(code, 0)
            self.assertTrue(report_path.exists())
            text = report_path.read_text(encoding="utf-8")
            self.assertIn("Per-policy summary", text)
            self.assertIn("BCCT", text)
            self.assertIn("Caveats", text)

    def test_report_without_results_returns_an_error_code(self):
        with tempfile.TemporaryDirectory() as directory:
            code, output = run_cli(["report", "--results", directory])
            self.assertEqual(code, 2)
            self.assertIn("no summary.json", output)

    def test_no_command_prints_help(self):
        with self.assertRaises(SystemExit):
            run_cli([])


if __name__ == "__main__":
    unittest.main()
