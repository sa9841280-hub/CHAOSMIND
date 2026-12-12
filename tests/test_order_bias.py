"""Tests for the Phase 1.1 shuffled-scripted baseline and its analysis.

The tests pin the properties the follow-up depends on: the order is a
permutation, it is reproducible from a seed, it varies across seeds, it never
exceeds the budget, it records itself in the trace, and it cannot see the hidden
explanation.
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from chaosmind.benchmark.generator import build_benchmark
from chaosmind.evaluation.metrics import record_from_episode
from chaosmind.evaluation.order_bias import (
    build_analysis,
    run_order_bias_study,
)
from chaosmind.experiments.runner import run_episode
from chaosmind.policies import (
    EXPLORATORY_POLICIES,
    FOLLOW_UP_POLICIES,
    POLICY_FACTORIES,
    PREREGISTERED_POLICIES,
    SelectionContext,
    build_policy,
)
from tests.helpers import make_task, make_view


def context_for(view, budget=10.0, seed=0, remaining=None):
    return SelectionContext(
        step=0,
        view=view,
        posterior=tuple(view.prior),
        history=(),
        remaining=tuple(remaining or [experiment.id for experiment in view.experiments]),
        remaining_budget=budget,
        rng=__import__("random").Random(seed),
        seed=seed,
    )


def uniform_view(n_experiments=5, costs=None):
    likelihood = [
        [[0.5, 0.5] for _ in range(n_experiments)],
        [[0.5, 0.5] for _ in range(n_experiments)],
    ]
    return make_view(likelihood, costs=costs or tuple(1.0 for _ in range(n_experiments)))


class TestRegistryPlacement(unittest.TestCase):
    def test_shuffled_policy_is_registered_but_not_preregistered(self):
        self.assertIn("scripted_shuffled", POLICY_FACTORIES)
        self.assertNotIn("scripted_shuffled", PREREGISTERED_POLICIES)
        self.assertNotIn("scripted_shuffled", EXPLORATORY_POLICIES)
        self.assertEqual(FOLLOW_UP_POLICIES, ("scripted_shuffled",))

    def test_the_original_six_are_unchanged(self):
        self.assertEqual(
            PREREGISTERED_POLICIES,
            ("random", "scripted", "greedy_fix", "eig_cost_blind", "eig_cost_aware", "falsification"),
        )
        self.assertEqual(len(PREREGISTERED_POLICIES), 6)


class TestShuffledOrder(unittest.TestCase):
    def test_order_is_a_permutation_of_the_declared_experiments(self):
        view = uniform_view()
        policy = build_policy("scripted_shuffled")
        order = policy.planned_order(view, seed=3)
        self.assertEqual(sorted(order), sorted(experiment.id for experiment in view.experiments))
        self.assertEqual(len(set(order)), len(order))

    def test_same_seed_gives_the_same_order(self):
        view = uniform_view()
        policy = build_policy("scripted_shuffled")
        self.assertEqual(policy.planned_order(view, 11), policy.planned_order(view, 11))

    def test_different_seeds_give_different_orders(self):
        view = uniform_view(n_experiments=8)
        policy = build_policy("scripted_shuffled")
        orders = {policy.planned_order(view, seed) for seed in range(30)}
        self.assertGreater(len(orders), 1)

    def test_order_is_not_tied_to_the_task_truth(self):
        view = uniform_view()
        policy = build_policy("scripted_shuffled")
        first = policy.select(context_for(view, seed=5))
        second = policy.select(context_for(view, seed=5))
        self.assertEqual(first, second)
        # The policy has no reference to a task or a truth object at all.
        self.assertFalse(hasattr(policy, "truth"))

    def test_follows_the_shuffled_order_not_the_declared_one(self):
        view = uniform_view(n_experiments=6)
        policy = build_policy("scripted_shuffled")
        order = policy.planned_order(view, seed=8)
        chosen = policy.select(context_for(view, seed=8))
        self.assertEqual(chosen, order[0])
        self.assertEqual(policy.select(context_for(view, seed=8, remaining=order[1:])), order[1])

    def test_skips_unaffordable_entries(self):
        view = uniform_view(n_experiments=4, costs=(9.0, 1.0, 1.0, 1.0))
        policy = build_policy("scripted_shuffled")
        order = policy.planned_order(view, seed=2)
        affordable = [eid for eid in order if view.experiment(eid).cost <= 1.5]
        self.assertEqual(policy.select(context_for(view, budget=1.5, seed=2)), affordable[0])
        self.assertNotEqual(view.experiment(policy.select(context_for(view, budget=1.5, seed=2))).cost, 9.0)

    def test_no_affordable_experiment_raises(self):
        from chaosmind.policies import PolicyError

        view = uniform_view(n_experiments=2)
        with self.assertRaises(PolicyError):
            build_policy("scripted_shuffled").select(context_for(view, budget=0.0))
        with self.assertRaises(PolicyError):
            build_policy("scripted").select(context_for(view, budget=0.0))


class TestShuffledEpisode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = build_benchmark()["dev"]

    def test_budget_is_enforced(self):
        for task in self.tasks[:8]:
            for budget in (0.5, 1.0, 2.5):
                episode = run_episode(task, build_policy("scripted_shuffled"), budget, 0.8, seed=4)
                self.assertLessEqual(episode.total_experiment_cost, budget + 1e-9, msg=task.task_id)

    def test_order_is_recorded_in_the_trace(self):
        task = self.tasks[2]
        policy = build_policy("scripted_shuffled")
        episode = run_episode(task, policy, 6.0, 0.8, seed=9)
        expected = policy.planned_order(task.view, 9)
        self.assertEqual(episode.policy_order, expected)
        record = record_from_episode("test", task, episode)
        self.assertEqual(record.declared_order, ">".join(expected))
        self.assertTrue(record.declared_order.startswith(expected[0]))

    def test_other_policies_record_no_planned_order(self):
        task = self.tasks[2]
        for name in ("scripted", "random", "eig_cost_aware"):
            episode = run_episode(task, build_policy(name), 6.0, 0.8, seed=9)
            self.assertIsNone(episode.policy_order, msg=name)
            self.assertEqual(record_from_episode("test", task, episode).declared_order, "")

    def test_same_seed_reproduces_the_whole_episode(self):
        task = self.tasks[4]
        first = run_episode(task, build_policy("scripted_shuffled"), 6.0, 0.8, seed=13)
        second = run_episode(task, build_policy("scripted_shuffled"), 6.0, 0.8, seed=13)
        self.assertEqual(first.policy_order, second.policy_order)
        self.assertEqual(first.experiment_ids, second.experiment_ids)
        self.assertEqual(first.outcomes, second.outcomes)

    def test_different_seeds_change_the_order(self):
        task = self.tasks[4]
        orders = {
            run_episode(task, build_policy("scripted_shuffled"), 6.0, 0.8, seed=seed).policy_order
            for seed in range(12)
        }
        self.assertGreater(len(orders), 1)

    def test_original_scripted_order_is_unchanged(self):
        task = self.tasks[0]
        episode = run_episode(task, build_policy("scripted"), 20.0, 0.8, seed=1)
        declared = tuple(experiment.id for experiment in task.view.experiments)
        self.assertEqual(episode.experiment_ids, declared[: len(episode.experiment_ids)])

    def test_shuffled_order_starts_at_a_random_position(self):
        task = self.tasks[0]
        first_choices = set()
        for seed in range(20):
            episode = run_episode(task, build_policy("scripted_shuffled"), 6.0, 0.8, seed=seed)
            if episode.experiment_ids:
                first_choices.add(episode.experiment_ids[0])
        self.assertGreater(len(first_choices), 1)


class TestStudyAnalysis(unittest.TestCase):
    def test_small_study_writes_all_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            outdir = Path(directory) / "study"
            result, analysis = run_order_bias_study(
                outdir=outdir,
                run_id="test-study",
                splits=("dev",),
                budget_levels=("medium",),
                replicates=1,
            )
            self.assertEqual(len(result.records), 24 * 4)
            self.assertEqual(len(analysis["cells"]), 4)
            for name in ("runs.csv", "summary.json", "manifest.json", "analysis.json", "order_bias.md"):
                self.assertTrue((outdir / name).exists(), msg=name)
            manifest = json.loads((outdir / "manifest.json").read_text(encoding="utf-8"))
            self.assertIn("exploratory", manifest["status"])
            self.assertIn("analysis.json", manifest["files"])

            scripted_rows = [row for row in analysis["comparisons"] if row["policy"] == "scripted"]
            self.assertTrue(scripted_rows)
            self.assertIn("construction", analysis)
            self.assertTrue(analysis["construction"]["by_position"])
            self.assertIn("influence", analysis)

    def test_constructing_analysis_twice_gives_identical_primary_numbers(self):
        result, first = run_order_bias_study(splits=("dev",), budget_levels=("medium",), replicates=1)
        benchmark = build_benchmark(result.spec.master_seed)
        tasks = list(benchmark["dev"])
        second = build_analysis(result, tasks, ("dev",), ("medium",))
        key = lambda row: (row["split"], row["budget_level"], row["policy"], row["comparison"], row["metric"])
        a = {key(row): row["mean_diff"] for row in first["comparisons"]}
        b = {key(row): row["mean_diff"] for row in second["comparisons"]}
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
