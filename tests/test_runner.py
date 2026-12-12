"""Tests for the episode loop: budgets, stopping rules and reproducibility."""

from __future__ import annotations

import unittest

from chaosmind.benchmark.generator import build_benchmark, build_edge_case_tasks
from chaosmind.experiments.runner import DEFAULT_MAX_STEPS, STOP_REASONS, run_episode
from chaosmind.policies import PolicyError, build_policy
from chaosmind.policies.base import Policy
from tests.helpers import make_task, make_view, perfect_test_view


class BadPolicy(Policy):
    name = "bad"

    def __init__(self, returned: str) -> None:
        self._returned = returned

    def select(self, context) -> str:
        return self._returned


class TestBudgetEnforcement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = build_benchmark()["dev"]

    def test_total_cost_never_exceeds_budget(self):
        for task in self.tasks:
            for budget in (0.5, 1.0, 2.5, 6.0):
                for name in ("random", "scripted", "eig_cost_aware"):
                    episode = run_episode(task, build_policy(name), budget, 0.9, seed=3)
                    self.assertLessEqual(
                        episode.total_experiment_cost, budget + 1e-9, msg=f"{task.task_id} {name}"
                    )

    def test_zero_budget_runs_nothing(self):
        task = self.tasks[0]
        episode = run_episode(task, build_policy("eig_cost_aware"), 0.0, 0.9, seed=1)
        self.assertEqual(episode.n_experiments, 0)
        self.assertEqual(episode.stop_reason, "budget")

    def test_negative_budget_raises(self):
        with self.assertRaises(ValueError):
            run_episode(self.tasks[0], build_policy("random"), -1.0, 0.9, seed=1)

    def test_invalid_delta_raises(self):
        with self.assertRaises(ValueError):
            run_episode(self.tasks[0], build_policy("random"), 5.0, 0.0, seed=1)
        with self.assertRaises(ValueError):
            run_episode(self.tasks[0], build_policy("random"), 5.0, 1.5, seed=1)

    def test_no_experiment_is_repeated(self):
        task = self.tasks[1]
        episode = run_episode(task, build_policy("random"), 50.0, 0.99, seed=4)
        self.assertEqual(len(set(episode.experiment_ids)), len(episode.experiment_ids))

    def test_max_steps_is_respected(self):
        task = self.tasks[1]
        episode = run_episode(task, build_policy("random"), 500.0, 0.999, seed=1, max_steps=2)
        self.assertLessEqual(episode.n_experiments, 2)


class TestStopping(unittest.TestCase):
    def test_stops_when_posterior_reaches_threshold(self):
        task = make_task(perfect_test_view(), truth_index=0)
        episode = run_episode(task, build_policy("eig_cost_aware"), 10.0, 0.9, seed=1)
        self.assertEqual(episode.stop_reason, "threshold")
        self.assertEqual(episode.n_experiments, 1)
        self.assertTrue(episode.correct)

    def test_prior_above_threshold_stops_immediately(self):
        view = make_view([[[1.0, 0.0]], [[0.0, 1.0]]], costs=(1.0,), prior=[0.98, 0.02])
        task = make_task(view, truth_index=0)
        episode = run_episode(task, build_policy("random"), 10.0, 0.9, seed=1)
        self.assertEqual(episode.n_experiments, 0)
        self.assertEqual(episode.stop_reason, "prior_threshold")
        self.assertTrue(episode.correct)

    def test_all_stop_reasons_are_declared(self):
        self.assertTrue(set(STOP_REASONS) >= {"threshold", "budget", "max_steps"})

    def test_uninformative_task_cannot_reach_threshold(self):
        task = build_edge_case_tasks()[0]
        episode = run_episode(task, build_policy("eig_cost_aware"), 100.0, 0.9, seed=1)
        self.assertNotEqual(episode.stop_reason, "threshold")
        self.assertIsNone(episode.n_to_true_delta)

    def test_impossible_observation_does_not_break_the_episode(self):
        # Likelihoods here have exact zeros, so a very unlikely draw would give
        # a zero column. The floor in the posterior keeps the run alive.
        view = make_view([[[1.0, 0.0], [1.0, 0.0]], [[0.0, 1.0], [0.0, 1.0]]], costs=(1.0, 1.0))
        task = make_task(view, truth_index=1)
        episode = run_episode(task, build_policy("random"), 10.0, 0.999, seed=2)
        self.assertEqual(len(episode.final_posterior), 2)
        self.assertAlmostEqual(sum(episode.final_posterior), 1.0, places=9)


class TestPolicyContract(unittest.TestCase):
    def test_unaffordable_choice_raises(self):
        task = make_task(perfect_test_view(costs=(5.0, 5.0)), truth_index=0)
        with self.assertRaises(PolicyError):
            run_episode(task, BadPolicy("nope"), 10.0, 0.9, seed=1)

    def test_unknown_experiment_raises(self):
        task = make_task(perfect_test_view(), truth_index=0)
        with self.assertRaises(PolicyError):
            run_episode(task, BadPolicy("e99"), 10.0, 0.9, seed=1)


class TestReproducibility(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.task = build_benchmark()["dev"][3]

    def test_same_seed_reproduces_the_episode(self):
        first = run_episode(self.task, build_policy("eig_cost_aware"), 6.0, 0.9, seed=11)
        second = run_episode(self.task, build_policy("eig_cost_aware"), 6.0, 0.9, seed=11)
        self.assertEqual(first.experiment_ids, second.experiment_ids)
        self.assertEqual(first.outcomes, second.outcomes)
        self.assertEqual(first.final_posterior, second.final_posterior)
        self.assertEqual(first.final_diagnosis, second.final_diagnosis)

    def test_different_seeds_can_change_the_run(self):
        runs = {
            run_episode(self.task, build_policy("random"), 6.0, 0.9, seed=seed).experiment_ids
            for seed in range(15)
        }
        self.assertGreater(len(runs), 1)

    def test_trace_is_complete(self):
        episode = run_episode(self.task, build_policy("eig_cost_aware"), 6.0, 0.9, seed=5)
        for index, step in enumerate(episode.steps):
            self.assertEqual(step.step, index)
            self.assertAlmostEqual(sum(step.posterior_after), 1.0, places=9)
            self.assertGreaterEqual(step.entropy_before, 0.0)
            self.assertGreaterEqual(step.realised_reduction, 0.0)

    def test_experiment_costs_are_counted(self):
        episode = run_episode(self.task, build_policy("scripted"), 6.0, 0.9, seed=5)
        expected = sum(
            self.task.view.experiment(experiment_id).cost for experiment_id in episode.experiment_ids
        )
        self.assertAlmostEqual(episode.total_experiment_cost, expected, places=9)

    def test_selection_overhead_is_recorded(self):
        episode = run_episode(self.task, build_policy("eig_cost_aware"), 6.0, 0.9, seed=5)
        self.assertGreaterEqual(episode.total_selection_seconds, 0.0)
        self.assertAlmostEqual(
            episode.total_selection_seconds, sum(step.selection_seconds for step in episode.steps), places=9
        )


class TestMetricsUnderTheLoop(unittest.TestCase):
    def test_n_to_true_delta_is_consistent_with_the_trace(self):
        task = build_benchmark()["dev"][5]
        episode = run_episode(task, build_policy("eig_cost_aware"), 20.0, 0.9, seed=2)
        if episode.n_to_true_delta is None:
            self.assertTrue(all(step.posterior_after[task.truth.hypothesis_index] < 0.9 for step in episode.steps))
        else:
            step = episode.steps[episode.n_to_true_delta - 1]
            self.assertGreaterEqual(step.posterior_after[task.truth.hypothesis_index], 0.9 - 1e-9)

    def test_default_max_steps_is_finite(self):
        self.assertGreater(DEFAULT_MAX_STEPS, 0)


if __name__ == "__main__":
    unittest.main()
