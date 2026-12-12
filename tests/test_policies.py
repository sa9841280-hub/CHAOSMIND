"""Tests for the six pre-registered policies and the exploratory one."""

from __future__ import annotations

import random
import unittest

from chaosmind.benchmark.generator import build_benchmark
from chaosmind.policies import (
    EXPLORATORY_POLICIES,
    POLICY_FACTORIES,
    PREREGISTERED_POLICIES,
    PolicyError,
    SelectionContext,
    build_policy,
)
from chaosmind.policies.falsification import consistent_set
from tests.helpers import make_view


def context_for(view, remaining=None, budget=10.0, posterior=None, history=(), rng=None, step=0):
    return SelectionContext(
        step=step,
        view=view,
        posterior=tuple(posterior if posterior is not None else view.prior),
        history=tuple(history),
        remaining=tuple(remaining if remaining is not None else [e.id for e in view.experiments]),
        remaining_budget=budget,
        rng=rng or random.Random(0),
    )


class TestRegistry(unittest.TestCase):
    def test_six_preregistered_policies_exist(self):
        self.assertEqual(len(PREREGISTERED_POLICIES), 6)
        for name in PREREGISTERED_POLICIES:
            self.assertIn(name, POLICY_FACTORIES)
            self.assertEqual(build_policy(name).name, name)

    def test_exploratory_policy_is_separate(self):
        self.assertEqual(EXPLORATORY_POLICIES, ("eig_decision_cost_aware",))
        self.assertFalse(set(EXPLORATORY_POLICIES) & set(PREREGISTERED_POLICIES))

    def test_unknown_policy_raises(self):
        with self.assertRaises(ValueError):
            build_policy("does_not_exist")


class TestSelectionContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = build_benchmark()["dev"]

    def test_every_policy_returns_an_affordable_experiment(self):
        for task in self.tasks[:6]:
            budget = 3.0
            for name in PREREGISTERED_POLICIES + EXPLORATORY_POLICIES:
                policy = build_policy(name)
                context = context_for(task.view, budget=budget)
                choice = policy.select(context)
                self.assertIn(choice, [experiment.id for experiment in task.view.experiments])
                self.assertLessEqual(task.view.experiment(choice).cost, budget + 1e-12)

    def test_policy_with_no_affordable_experiment_raises(self):
        view = make_view([[[0.5, 0.5]], [[0.5, 0.5]]], costs=(5.0,))
        context = context_for(view, budget=0.0)
        for name in PREREGISTERED_POLICIES + EXPLORATORY_POLICIES:
            with self.assertRaises(PolicyError):
                build_policy(name).select(context)

    def test_policies_do_not_use_state_between_calls(self):
        view = make_view([[[1.0, 0.0]], [[0.0, 1.0]]], costs=(1.0,))
        policy = build_policy("eig_cost_aware")
        first = policy.select(context_for(view))
        second = policy.select(context_for(view))
        self.assertEqual(first, second)

    def test_policies_are_identical_models_see_identical_choices(self):
        view = make_view([[[1.0, 0.0]], [[0.0, 1.0]]], costs=(1.0,))
        first = build_policy("eig_cost_aware").select(context_for(view))
        second = build_policy("eig_cost_aware").select(context_for(view))
        self.assertEqual(first, second)


class TestRandom(unittest.TestCase):
    def test_reproducible_for_a_seed(self):
        view = make_view(
            [[[0.5, 0.5], [0.5, 0.5], [0.5, 0.5]], [[0.5, 0.5], [0.5, 0.5], [0.5, 0.5]]],
            costs=(1.0, 1.0, 1.0),
        )
        policy = build_policy("random")
        a = [policy.select(context_for(view, rng=random.Random(7))) for _ in range(5)]
        b = [policy.select(context_for(view, rng=random.Random(7))) for _ in range(5)]
        self.assertEqual(a, b)

    def test_different_seeds_can_differ(self):
        view = make_view(
            [[[0.5, 0.5], [0.5, 0.5], [0.5, 0.5]], [[0.5, 0.5], [0.5, 0.5], [0.5, 0.5]]],
            costs=(1.0, 1.0, 1.0),
        )
        policy = build_policy("random")
        choices = {policy.select(context_for(view, rng=random.Random(seed))) for seed in range(20)}
        self.assertGreater(len(choices), 1)


class TestScripted(unittest.TestCase):
    def test_follows_declared_order(self):
        view = make_view(
            [[[0.5, 0.5], [0.5, 0.5], [0.5, 0.5]], [[0.5, 0.5], [0.5, 0.5], [0.5, 0.5]]],
            costs=(1.0, 1.0, 1.0),
        )
        policy = build_policy("scripted")
        self.assertEqual(policy.select(context_for(view)), "e0")
        self.assertEqual(policy.select(context_for(view, remaining=("e1", "e2"))), "e1")

    def test_skips_unaffordable_entries(self):
        view = make_view(
            [[[0.5, 0.5], [0.5, 0.5]], [[0.5, 0.5], [0.5, 0.5]]], costs=(9.0, 1.0)
        )
        self.assertEqual(build_policy("scripted").select(context_for(view, budget=1.5)), "e1")


class TestGreedyFix(unittest.TestCase):
    def test_picks_the_highest_expected_fix_probability(self):
        view = make_view(
            [[[0.5, 0.5], [0.5, 0.5], [0.5, 0.5]], [[0.5, 0.5], [0.5, 0.5], [0.5, 0.5]]],
            costs=(1.0, 1.0, 1.0),
            fix_success=[[0.1, 0.1], [0.9, 0.1], [0.2, 0.2]],
        )
        choice = build_policy("greedy_fix").select(context_for(view))
        self.assertEqual(choice, "e1")

    def test_ignores_information(self):
        # e0 is perfectly informative but useless as a fix; e1 is useless as
        # information but resolves the failure. Greedy must pick e1.
        view = make_view(
            [[[1.0, 0.0], [0.5, 0.5]], [[0.0, 1.0], [0.5, 0.5]]],
            costs=(1.0, 1.0),
            fix_success=[[0.05, 0.05], [0.9, 0.9]],
        )
        self.assertEqual(build_policy("greedy_fix").select(context_for(view)), "e1")
        self.assertEqual(build_policy("eig_cost_aware").select(context_for(view)), "e0")


class TestInformationGain(unittest.TestCase):
    def test_cost_aware_prefers_the_cheaper_equivalent(self):
        view = make_view(
            [[[1.0, 0.0], [1.0, 0.0], [1.0, 0.0]], [[0.0, 1.0], [0.0, 1.0], [0.0, 1.0]]],
            costs=(3.0, 1.0, 2.0),
        )
        self.assertEqual(build_policy("eig_cost_aware").select(context_for(view)), "e1")

    def test_cost_blind_ignores_cost(self):
        view = make_view(
            [[[1.0, 0.0], [1.0, 0.0], [1.0, 0.0]], [[0.0, 1.0], [0.0, 1.0], [0.0, 1.0]]],
            costs=(3.0, 1.0, 2.0),
        )
        # All three carry the same information, so the first one wins.
        self.assertEqual(build_policy("eig_cost_blind").select(context_for(view)), "e0")

    def test_prefers_the_informative_experiment(self):
        view = make_view(
            [[[1.0, 0.0], [0.5, 0.5]], [[0.0, 1.0], [0.5, 0.5]]], costs=(1.0, 1.0)
        )
        self.assertEqual(build_policy("eig_cost_blind").select(context_for(view)), "e0")

    def test_zero_cost_does_not_crash(self):
        view = make_view([[[1.0, 0.0], [1.0, 0.0]], [[0.0, 1.0], [0.0, 1.0]]], costs=(0.0, 1.0))
        self.assertEqual(build_policy("eig_cost_aware").select(context_for(view, budget=1.0)), "e0")

    def test_no_information_available_still_returns_a_choice(self):
        view = make_view(
            [[[0.5, 0.5], [0.5, 0.5]], [[0.5, 0.5], [0.5, 0.5]]], costs=(1.0, 1.0)
        )
        self.assertIn(build_policy("eig_cost_aware").select(context_for(view)), ("e0", "e1"))


class TestFalsification(unittest.TestCase):
    def test_eliminates_the_impossible_hypothesis(self):
        view = make_view([[[1.0, 0.0]], [[0.0, 1.0]]], costs=(1.0,))
        task_view = view
        from chaosmind.experiments.runner import run_episode
        from tests.helpers import make_task

        task = make_task(task_view, truth_index=0)
        episode = run_episode(task, build_policy("falsification"), budget=5.0, delta=0.9, seed=1)
        self.assertEqual(episode.n_experiments, 1)
        self.assertTrue(episode.correct)

    def test_consistent_set_after_a_clean_observation(self):
        view = make_view([[[1.0, 0.0]], [[0.0, 1.0]]], costs=(1.0,))
        from chaosmind.policies.base import Observation

        observation = Observation(
            experiment_id="e0", cost=1.0, outcome="o0", outcome_index=0,
            entropy_before=0.0, entropy_after=0.0,
        )
        context = context_for(view, history=(observation,), posterior=[0.999, 0.001])
        self.assertEqual(consistent_set(context), (0,))

    def test_noise_above_threshold_prevents_elimination(self):
        # Both hypotheses give the observed outcome probability at or above the
        # consistency threshold, so the falsification rule cannot remove either.
        # This is its documented weakness under noise, and the test pins it.
        view = make_view(
            [[[0.6, 0.2, 0.2]], [[0.5, 0.3, 0.2]]], costs=(1.0,)
        )
        from chaosmind.policies.base import Observation

        observation = Observation(
            experiment_id="e0", cost=1.0, outcome="o0", outcome_index=0,
            entropy_before=0.0, entropy_after=0.0,
        )
        context = context_for(view, history=(observation,), posterior=[0.1, 0.9])
        self.assertEqual(consistent_set(context), (0, 1))

    def test_falls_back_to_all_hypotheses_when_nothing_is_consistent(self):
        view = make_view([[[1.0, 0.0]], [[1.0, 0.0]]], costs=(1.0,))
        from chaosmind.policies.base import Observation

        observation = Observation(
            experiment_id="e0", cost=1.0, outcome="o1", outcome_index=1,
            entropy_before=0.0, entropy_after=0.0,
        )
        context = context_for(view, history=(observation,), posterior=[0.5, 0.5])
        self.assertEqual(consistent_set(context), ())
        self.assertIn(build_policy("falsification").select(context), ("e0",))

    def test_invalid_threshold_raises(self):
        from chaosmind.policies.falsification import LogicalFalsificationPolicy

        with self.assertRaises(ValueError):
            LogicalFalsificationPolicy(threshold=0.0)


if __name__ == "__main__":
    unittest.main()
