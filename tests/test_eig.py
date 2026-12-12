"""Tests for expected information gain, including a comparison against sampling."""

from __future__ import annotations

import math
import random
import unittest

from chaosmind.inference.eig import (
    entropy_before_and_after,
    expected_information_gain,
    expected_information_gain_about_actions,
    nested_mc_eig,
    outcome_marginals,
    posterior_given_outcome,
    sample_plugin_eig,
)


class TestExactEig(unittest.TestCase):
    def test_perfect_binary_test_gains_one_bit(self):
        gain = expected_information_gain([0.5, 0.5], [[1.0, 0.0], [0.0, 1.0]])
        self.assertAlmostEqual(gain, math.log(2.0), places=12)

    def test_uninformative_experiment_gains_nothing(self):
        gain = expected_information_gain([0.3, 0.7], [[0.5, 0.5], [0.5, 0.5]])
        self.assertAlmostEqual(gain, 0.0, places=12)

    def test_identical_columns_gain_nothing(self):
        gain = expected_information_gain(
            [0.25] * 4, [[0.2, 0.8], [0.2, 0.8], [0.2, 0.8], [0.2, 0.8]]
        )
        self.assertAlmostEqual(gain, 0.0, places=12)

    def test_deterministic_prior_gains_nothing(self):
        gain = expected_information_gain([1.0, 0.0], [[1.0, 0.0], [0.0, 1.0]])
        self.assertAlmostEqual(gain, 0.0, places=12)

    def test_gain_is_never_negative(self):
        rng = random.Random(3)
        for _ in range(50):
            n = rng.randint(2, 6)
            prior = [rng.random() for _ in range(n)]
            total = sum(prior)
            prior = [value / total for value in prior]
            likelihood = []
            for _ in range(n):
                counts = [rng.random() for _ in range(3)]
                s = sum(counts)
                likelihood.append([value / s for value in counts])
            self.assertGreaterEqual(expected_information_gain(prior, likelihood), 0.0)

    def test_entropy_pair_is_consistent(self):
        before, after = entropy_before_and_after([0.5, 0.5], [[1.0, 0.0], [0.0, 1.0]])
        self.assertAlmostEqual(before, math.log(2.0), places=12)
        self.assertAlmostEqual(after, 0.0, places=12)

    def test_marginals_sum_to_one(self):
        marginals = outcome_marginals([0.3, 0.7], [[0.9, 0.1], [0.2, 0.8]])
        self.assertAlmostEqual(math.fsum(marginals), 1.0, places=12)
        self.assertAlmostEqual(marginals[0], 0.3 * 0.9 + 0.7 * 0.2, places=12)

    def test_posterior_given_impossible_outcome_raises(self):
        with self.assertRaises(ValueError):
            posterior_given_outcome([0.5, 0.5], [[1.0, 0.0], [1.0, 0.0]], 1)

    def test_more_information_than_entropy_is_impossible(self):
        prior = [0.5, 0.25, 0.25]
        likelihood = [[1.0, 0.0], [0.0, 1.0], [0.0, 1.0]]
        gain = expected_information_gain(prior, likelihood)
        self.assertLessEqual(gain, math.log(3.0) + 1e-12)


class TestDecisionTargeted(unittest.TestCase):
    def test_action_target_never_exceeds_hypothesis_target(self):
        prior = [0.4, 0.3, 0.2, 0.1]
        likelihood = [[0.9, 0.1], [0.2, 0.8], [0.5, 0.5], [0.1, 0.9]]
        action_index = [0, 0, 1, 1]
        full = expected_information_gain(prior, likelihood)
        targeted = expected_information_gain_about_actions(prior, likelihood, action_index)
        self.assertLessEqual(targeted, full + 1e-12)

    def test_singleton_actions_reduce_to_full_gain(self):
        prior = [0.4, 0.6]
        likelihood = [[0.8, 0.2], [0.3, 0.7]]
        full = expected_information_gain(prior, likelihood)
        targeted = expected_information_gain_about_actions(prior, likelihood, [0, 1])
        self.assertAlmostEqual(full, targeted, places=12)


class TestSamplingEstimators(unittest.TestCase):
    def test_plugin_estimate_converges_to_exact(self):
        prior = [0.3, 0.3, 0.4]
        likelihood = [[0.7, 0.2, 0.1], [0.2, 0.6, 0.2], [0.1, 0.2, 0.7]]
        exact = expected_information_gain(prior, likelihood)
        estimate = sample_plugin_eig(prior, likelihood, random.Random(11), samples=4000)
        self.assertAlmostEqual(estimate, exact, delta=0.05)

    def test_plugin_estimate_is_reproducible_for_a_seed(self):
        prior = [0.5, 0.5]
        likelihood = [[0.8, 0.2], [0.3, 0.7]]
        first = sample_plugin_eig(prior, likelihood, random.Random(5), samples=200)
        second = sample_plugin_eig(prior, likelihood, random.Random(5), samples=200)
        self.assertEqual(first, second)

    def test_nested_estimate_is_in_the_right_region(self):
        prior = [0.5, 0.5]
        likelihood = [[0.9, 0.1], [0.1, 0.9]]
        exact = expected_information_gain(prior, likelihood)
        estimate = nested_mc_eig(prior, likelihood, random.Random(2), outer_samples=4000, inner_samples=50)
        self.assertAlmostEqual(estimate, exact, delta=0.08)

    def test_nested_estimate_is_biased_when_inner_sample_is_tiny(self):
        # With a single inner draw the estimator is biased, and the bias here is
        # upward: log(1 / p_hat) is large whenever the one inner draw misses the
        # observed outcome. The test pins that the bias exists and is not small,
        # which is why the policies use the exact calculation instead.
        prior = [0.5, 0.5]
        likelihood = [[0.95, 0.05], [0.05, 0.95]]
        exact = expected_information_gain(prior, likelihood)
        biased = nested_mc_eig(prior, likelihood, random.Random(9), outer_samples=2000, inner_samples=1)
        self.assertGreater(abs(biased - exact), 0.05)

    def test_invalid_sample_counts_raise(self):
        with self.assertRaises(ValueError):
            sample_plugin_eig([0.5, 0.5], [[1.0, 0.0], [0.0, 1.0]], random.Random(0), samples=0)
        with self.assertRaises(ValueError):
            nested_mc_eig([0.5, 0.5], [[1.0, 0.0], [0.0, 1.0]], random.Random(0), outer_samples=0)


if __name__ == "__main__":
    unittest.main()
