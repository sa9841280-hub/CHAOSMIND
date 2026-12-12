"""Tests for the posterior, its numerics and its edge cases."""

from __future__ import annotations

import math
import unittest

from chaosmind.hypotheses.posterior import (
    LOG_FLOOR,
    PosteriorError,
    argmax,
    collapse_to_actions,
    entropy,
    kl_divergence,
    log_probs,
    normalised_entropy,
    posterior_update,
    probs_from_log,
)


class TestNormalisation(unittest.TestCase):
    def test_probs_from_log_sums_to_one(self):
        probs = probs_from_log([-1.0, -2.0, -3.0])
        self.assertAlmostEqual(math.fsum(probs), 1.0, places=12)
        self.assertGreater(probs[0], probs[1])
        self.assertGreater(probs[1], probs[2])

    def test_equal_weights_are_uniform(self):
        probs = probs_from_log([5.0, 5.0, 5.0, 5.0])
        for value in probs:
            self.assertAlmostEqual(value, 0.25, places=12)

    def test_extreme_range_does_not_underflow(self):
        probs = probs_from_log([0.0] + [-500.0] * 3)
        self.assertAlmostEqual(math.fsum(probs), 1.0, places=12)
        self.assertAlmostEqual(probs[0], 1.0, places=9)
        self.assertTrue(all(value > 0.0 for value in probs))

    def test_all_zero_weights_raise(self):
        with self.assertRaises(PosteriorError):
            probs_from_log([-math.inf, -math.inf])

    def test_log_probs_floors_exact_zero(self):
        logs = log_probs([1.0, 0.0])
        self.assertEqual(logs[0], 0.0)
        self.assertEqual(logs[1], LOG_FLOOR)

    def test_invalid_probability_raises(self):
        with self.assertRaises(PosteriorError):
            log_probs([1.5, -0.5])


class TestPosteriorUpdate(unittest.TestCase):
    def test_perfect_observation_collapses_to_truth(self):
        posterior = posterior_update([0.5, 0.5], [1.0, 0.0])
        self.assertAlmostEqual(posterior[0], 1.0, places=6)
        self.assertLess(posterior[1], 1e-12)

    def test_matches_hand_calculation(self):
        posterior = posterior_update([0.5, 0.5], [0.75, 0.25])
        self.assertAlmostEqual(posterior[0], 0.75, places=12)
        self.assertAlmostEqual(posterior[1], 0.25, places=12)

    def test_two_updates_match_manual_bayes(self):
        first = posterior_update([0.5, 0.5], [0.9, 0.2])
        second = posterior_update(first, [0.1, 0.8])
        unnormalised = [0.5 * 0.9 * 0.1, 0.5 * 0.2 * 0.8]
        total = sum(unnormalised)
        self.assertAlmostEqual(second[0], unnormalised[0] / total, places=12)
        self.assertAlmostEqual(second[1], unnormalised[1] / total, places=12)

    def test_tiny_likelihoods_are_stable(self):
        posterior = posterior_update([1e-12, 1.0 - 1e-12], [1e-300, 1.0])
        self.assertAlmostEqual(math.fsum(posterior), 1.0, places=12)
        self.assertGreater(posterior[1], 0.999)

    def test_zero_likelihood_for_every_hypothesis_raises(self):
        with self.assertRaises(PosteriorError):
            posterior_update([0.5, 0.5], [0.0, 0.0])

    def test_negative_likelihood_raises(self):
        with self.assertRaises(PosteriorError):
            posterior_update([0.5, 0.5], [1.5, -0.5])

    def test_length_mismatch_raises(self):
        with self.assertRaises(PosteriorError):
            posterior_update([0.5, 0.5], [1.0])


class TestEntropy(unittest.TestCase):
    def test_two_equal_is_log_two(self):
        self.assertAlmostEqual(entropy([0.5, 0.5]), math.log(2.0), places=12)

    def test_deterministic_is_zero(self):
        self.assertEqual(entropy([1.0, 0.0, 0.0]), 0.0)

    def test_uniform_matches_log_n(self):
        n = 7
        self.assertAlmostEqual(entropy([1.0 / n] * n), math.log(n), places=12)

    def test_normalised_entropy_bounds(self):
        self.assertAlmostEqual(normalised_entropy([0.5, 0.5]), 1.0, places=12)
        self.assertEqual(normalised_entropy([1.0]), 0.0)

    def test_kl_zero_for_identical(self):
        self.assertAlmostEqual(kl_divergence([0.3, 0.7], [0.3, 0.7]), 0.0, places=12)


class TestUtilities(unittest.TestCase):
    def test_argmax_ties_take_lowest_index(self):
        self.assertEqual(argmax([0.5, 0.5]), 0)
        self.assertEqual(argmax([0.1, 0.8, 0.1]), 1)

    def test_collapse_to_actions_sums_groups(self):
        collapsed = collapse_to_actions([0.2, 0.3, 0.5], [0, 0, 1])
        self.assertAlmostEqual(collapsed[0], 0.5, places=12)
        self.assertAlmostEqual(collapsed[1], 0.5, places=12)

    def test_floor_is_finite(self):
        self.assertTrue(math.isfinite(LOG_FLOOR))


if __name__ == "__main__":
    unittest.main()
