"""Tests for task generation: determinism, validity, coverage and separation."""

from __future__ import annotations

import unittest

from chaosmind.benchmark.generator import (
    BENCHMARK_SEED,
    DEFAULT_BUDGET_LEVELS,
    DEFAULT_DELTA,
    FAMILIES,
    budget_for,
    build_benchmark,
    build_edge_case_tasks,
    make_task,
    task_cost_summary,
)
from chaosmind.hypotheses.posterior import entropy, posterior_update
from chaosmind.inference.eig import expected_information_gain


class TestBenchmarkShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.benchmark = build_benchmark()

    def test_at_least_thirty_tasks(self):
        total = sum(len(tasks) for tasks in self.benchmark.values())
        self.assertGreaterEqual(total, 30)

    def test_two_separate_splits(self):
        self.assertEqual(set(self.benchmark), {"dev", "eval"})
        self.assertEqual(len(self.benchmark["dev"]), len(self.benchmark["eval"]))

    def test_splits_do_not_share_tasks(self):
        dev = {task.task_id for task in self.benchmark["dev"]}
        held_out = {task.task_id for task in self.benchmark["eval"]}
        self.assertEqual(dev & held_out, set())

    def test_splits_do_not_share_seeds(self):
        dev = {task.seed for task in self.benchmark["dev"]}
        held_out = {task.seed for task in self.benchmark["eval"]}
        self.assertEqual(dev & held_out, set())

    def test_every_family_appears_in_both_splits(self):
        for split, tasks in self.benchmark.items():
            families = {task.family for task in tasks}
            self.assertEqual(families, {family.name for family in FAMILIES}, msg=split)

    def test_task_ids_are_unique(self):
        ids = [task.task_id for tasks in self.benchmark.values() for task in tasks]
        self.assertEqual(len(ids), len(set(ids)))

    def test_configurations_vary(self):
        configs = [tuple(task.config.as_dict().items()) for task in self.benchmark["dev"]]
        self.assertGreater(len(set(configs)), 6)


class TestTaskValidity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = [task for tasks in build_benchmark().values() for task in tasks]

    def test_prior_is_a_distribution(self):
        for task in self.tasks:
            self.assertAlmostEqual(sum(task.view.prior), 1.0, places=9)
            self.assertTrue(all(p > 0.0 for p in task.view.prior))

    def test_costs_are_positive_and_finite(self):
        for task in self.tasks:
            for experiment in task.view.experiments:
                self.assertGreater(experiment.cost, 0.0)
                self.assertLess(experiment.cost, 100.0)

    def test_truth_is_one_of_the_hypotheses(self):
        for task in self.tasks:
            ids = {hypothesis.id for hypothesis in task.view.hypotheses}
            self.assertIn(task.truth.hypothesis_id, ids)
            self.assertEqual(
                ids, {hypothesis.id for hypothesis in task.view.hypotheses}
            )

    def test_noise_rows_are_valid_distributions(self):
        for task in self.tasks:
            model = task.truth.likelihood
            for h_index in range(len(task.view.hypotheses)):
                for e_index in range(len(task.view.experiments)):
                    row = model.row(h_index, e_index)
                    self.assertAlmostEqual(sum(row), 1.0, places=9)
                    self.assertTrue(all(0.0 <= value <= 1.0 for value in row))

    def test_hypotheses_are_pairwise_distinguishable_without_noise(self):
        """The generator must not create permanently ambiguous pairs."""
        for task in self.tasks:
            n_h = len(task.view.hypotheses)
            n_e = len(task.view.experiments)
            patterns = {
                tuple(
                    max(range(len(task.view.experiments[e].outcomes)), key=lambda o: task.truth.likelihood.p(h, e, o))
                    for e in range(n_e)
                )
                for h in range(n_h)
            }
            self.assertEqual(len(patterns), n_h)

    def test_noise_level_matches_configuration(self):
        for task in self.tasks:
            if task.config.noise < 1e-9:
                continue
            model = task.truth.likelihood
            h = 0
            e = 0
            row = model.row(h, e)
            if len(row) > 1:
                self.assertLess(max(row), 1.0)


class TestDeterminism(unittest.TestCase):
    def test_same_seed_gives_identical_task(self):
        family = FAMILIES[1]
        first = make_task(family, "dev", 0, 12345)
        second = make_task(family, "dev", 0, 12345)
        self.assertEqual(first.view.prior, second.view.prior)
        self.assertEqual(first.truth.hypothesis_id, second.truth.hypothesis_id)
        self.assertEqual(
            [experiment.cost for experiment in first.view.experiments],
            [experiment.cost for experiment in second.view.experiments],
        )
        self.assertEqual(first.view.likelihood.probs, second.view.likelihood.probs)

    def test_different_seeds_give_different_tasks(self):
        family = FAMILIES[1]
        first = make_task(family, "dev", 0, 1)
        second = make_task(family, "dev", 1, 2)
        self.assertNotEqual(first.view.likelihood.probs, second.view.likelihood.probs)

    def test_benchmark_is_reproducible(self):
        again = build_benchmark()
        for split in ("dev", "eval"):
            self.assertEqual(
                [task.view.prior for task in again[split]],
                [task.view.prior for task in build_benchmark()[split]],
            )

    def test_master_seed_changes_the_benchmark(self):
        other = build_benchmark(master_seed=BENCHMARK_SEED + 1)
        original = build_benchmark()
        self.assertNotEqual(
            other["dev"][0].view.likelihood.probs, original["dev"][0].view.likelihood.probs
        )


class TestBudgets(unittest.TestCase):
    def test_budget_levels_increase(self):
        task = build_benchmark()["dev"][0]
        low = budget_for(task, "low")
        medium = budget_for(task, "medium")
        high = budget_for(task, "high")
        self.assertLess(low, medium)
        self.assertLess(medium, high)

    def test_budget_is_a_fraction_of_the_total_cost(self):
        task = build_benchmark()["dev"][0]
        total_cost = task_cost_summary(task)["total_cost"]
        self.assertAlmostEqual(
            budget_for(task, "medium"), DEFAULT_BUDGET_LEVELS["medium"] * total_cost, places=6
        )

    def test_no_budget_level_can_run_everything(self):
        task = build_benchmark()["dev"][0]
        total_cost = task_cost_summary(task)["total_cost"]
        self.assertLess(budget_for(task, "high"), total_cost)

    def test_unknown_level_raises(self):
        with self.assertRaises(ValueError):
            budget_for(build_benchmark()["dev"][0], "huge")

    def test_custom_levels_are_honoured(self):
        task = build_benchmark()["dev"][0]
        self.assertAlmostEqual(
            budget_for(task, "low", {"low": 0.5}), 0.5 * task_cost_summary(task)["total_cost"], places=6
        )

    def test_invalid_fraction_raises(self):
        task = build_benchmark()["dev"][0]
        with self.assertRaises(ValueError):
            budget_for(task, "low", {"low": 1.5})

    def test_delta_is_inside_the_unit_interval(self):
        self.assertTrue(0.0 < DEFAULT_DELTA <= 1.0)


class TestEdgeCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = build_edge_case_tasks()

    def test_edge_tasks_build(self):
        self.assertEqual(len(self.tasks), 3)

    def test_uninformative_task_cannot_be_learned_from(self):
        task = self.tasks[0]
        gains = [
            expected_information_gain(
                list(task.view.prior),
                [
                    list(task.view.likelihood.row(h, e))
                    for h in range(len(task.view.hypotheses))
                ],
            )
            for e in range(len(task.view.experiments))
        ]
        for gain in gains:
            self.assertAlmostEqual(gain, 0.0, places=9)

    def test_half_noise_task_has_nearly_identical_columns(self):
        task = self.tasks[1]
        first = task.view.likelihood.row(0, 0)
        second = task.view.likelihood.row(1, 0)
        for a, b in zip(first, second):
            self.assertAlmostEqual(a, b, places=9)

    def test_spiky_prior_is_still_a_distribution(self):
        task = self.tasks[2]
        self.assertAlmostEqual(sum(task.view.prior), 1.0, places=9)
        self.assertGreater(max(task.view.prior), 0.5)
        self.assertGreater(entropy(task.view.prior), 0.0)

    def test_update_on_impossible_observation_raises(self):
        with self.assertRaises(ValueError):
            posterior_update([0.5, 0.5], [0.0, 0.0])


if __name__ == "__main__":
    unittest.main()
