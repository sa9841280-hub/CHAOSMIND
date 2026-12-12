"""Information-theoretic scoring of experiments.

The central quantity is expected information gain (EIG), the mutual information
between the hidden hypothesis and the next outcome:

    EIG(e) = I(h ; o | e) = H(h) - E_{p(o|e)}[ H(h | o, e) ]

This is Lindley's 1956 formulation and it is prior art. This module implements
it; it does not claim it.

Two estimators are provided:

``expected_information_gain``
    Exact. The hypothesis set is finite and small, so the expectation over
    outcomes is computed in closed form. This is the *reference* calculation
    used by the policies and by the correctness tests.

``nested_mc_eig``
    A Monte Carlo estimator of the classic nested form, included so the error
    of a sampling estimator can be measured against the exact value. It is
    biased at finite inner sample counts (Rainforth et al. 2024, cited as R26
    in research/prior_art/REFERENCES.md).

``sample_plugin_eig``
    A cheaper alternative: sample the outcome, then compute the posterior
    entropy exactly and average. Its error is pure sampling error.

Decision-targeted gain replaces the hypothesis indicator with the *action*
indicator, so that the score measures information about the fix to apply
rather than about the full explanation.
"""

from __future__ import annotations

import math
import random
from typing import Sequence

from chaosmind.hypotheses.posterior import entropy

__all__ = [
    "outcome_marginals",
    "expected_information_gain",
    "expected_information_gain_about_actions",
    "posterior_given_outcome",
    "entropy_before_and_after",
    "sample_plugin_eig",
    "nested_mc_eig",
]


def outcome_marginals(prior: Sequence[float], likelihood: Sequence[Sequence[float]]) -> tuple[float, ...]:
    """p(o | e) = sum_h p(h) p(o | h, e) for each outcome index."""
    if not likelihood:
        raise ValueError("outcome_marginals: empty likelihood table")
    n_outcomes = len(likelihood[0])
    marginals = [0.0] * n_outcomes
    for h_index, row in enumerate(likelihood):
        p_h = prior[h_index]
        if p_h == 0.0:
            continue
        for o_index in range(n_outcomes):
            marginals[o_index] += p_h * row[o_index]
    total = math.fsum(marginals)
    if total <= 0.0:
        raise ValueError("outcome_marginals: every outcome has zero probability")
    return tuple(value / total for value in marginals)


def posterior_given_outcome(
    prior: Sequence[float], likelihood: Sequence[Sequence[float]], o_index: int
) -> tuple[float, ...]:
    """Posterior after observing outcome ``o_index`` from an experiment."""
    unnormalised = [
        prior[h_index] * likelihood[h_index][o_index] for h_index in range(len(prior))
    ]
    total = math.fsum(unnormalised)
    if total <= 0.0:
        raise ValueError("posterior_given_outcome: observation is impossible under the model")
    return tuple(value / total for value in unnormalised)


def entropy_before_and_after(
    prior: Sequence[float], likelihood: Sequence[Sequence[float]]
) -> tuple[float, float]:
    """Return (H(h), E_o[H(h | o, e)]).

    The difference is the exact expected information gain. The pair is returned
    so that the caller can also report the conditional entropy on its own.
    """
    h_before = entropy(prior)
    marginals = outcome_marginals(prior, likelihood)
    h_after = 0.0
    for o_index, p_o in enumerate(marginals):
        if p_o <= 0.0:
            continue
        h_after += p_o * entropy(posterior_given_outcome(prior, likelihood, o_index))
    return h_before, h_after


def expected_information_gain(prior: Sequence[float], likelihood: Sequence[Sequence[float]]) -> float:
    """Exact expected information gain in nats.

    Never negative: a negative value can only come from floating point drift,
    so it is clamped to zero.
    """
    h_before, h_after = entropy_before_and_after(prior, likelihood)
    return max(0.0, h_before - h_after)


def _action_probs(prior: Sequence[float], action_index: Sequence[int]) -> tuple[float, ...]:
    groups = [0.0] * (max(action_index) + 1)
    for value, group in zip(prior, action_index):
        groups[group] += value
    total = math.fsum(groups)
    return tuple(value / total for value in groups)


def expected_information_gain_about_actions(
    prior: Sequence[float],
    likelihood: Sequence[Sequence[float]],
    action_index: Sequence[int],
) -> float:
    """Decision-targeted EIG: I(action ; o | e) instead of I(h ; o | e).

    Used to test whether information about the decision is a better objective
    than information about the full explanation, as suggested by the
    query-targeted Bayesian design literature (R37, R38).
    """
    if len(prior) != len(action_index):
        raise ValueError("expected_information_gain_about_actions: length mismatch")
    h_actions_before = entropy(_action_probs(prior, action_index))
    marginals = outcome_marginals(prior, likelihood)
    h_actions_after = 0.0
    for o_index, p_o in enumerate(marginals):
        if p_o <= 0.0:
            continue
        posterior = posterior_given_outcome(prior, likelihood, o_index)
        h_actions_after += p_o * entropy(_action_probs(posterior, action_index))
    return max(0.0, h_actions_before - h_actions_after)


def sample_plugin_eig(
    prior: Sequence[float],
    likelihood: Sequence[Sequence[float]],
    rng: random.Random,
    samples: int = 2000,
) -> float:
    """Plug-in estimate: sample outcomes, average the exact posterior entropy.

    Unbiased in the limit and free of the inner-loop bias of ``nested_mc_eig``,
    but still a sampling estimate. Used to check the exact calculation.
    """
    if samples <= 0:
        raise ValueError("sample_plugin_eig: samples must be positive")
    marginals = outcome_marginals(prior, likelihood)
    cumulative = []
    running = 0.0
    for p_o in marginals:
        running += p_o
        cumulative.append(running)
    h_before = entropy(prior)
    total = 0.0
    for _ in range(samples):
        draw = rng.random()
        o_index = 0
        while o_index < len(cumulative) - 1 and draw > cumulative[o_index]:
            o_index += 1
        total += entropy(posterior_given_outcome(prior, likelihood, o_index))
    return max(0.0, h_before - total / samples)


def nested_mc_eig(
    prior: Sequence[float],
    likelihood: Sequence[Sequence[float]],
    rng: random.Random,
    outer_samples: int = 500,
    inner_samples: int = 50,
) -> float:
    """Nested Monte Carlo estimate with the classic finite-inner-sample bias.

    For each outer sample of (h, o) it estimates log p(o | e) from
    ``inner_samples`` inner hypothesis draws. This is the estimator that the
    prior-art review warns about (R26, R27): it is biased, and the bias does
    not disappear for a fixed inner count. With very few inner draws the bias is
    upward, because a single inner draw that misses the observed outcome makes
    its estimated probability small. It exists here to be measured, not to be
    used for selection.
    """
    if outer_samples <= 0 or inner_samples <= 0:
        raise ValueError("nested_mc_eig: sample counts must be positive")
    n_hypotheses = len(prior)
    n_outcomes = len(likelihood[0])
    h_indices = list(range(n_hypotheses))
    weights = list(prior)
    total = 0.0
    for _ in range(outer_samples):
        h_index = rng.choices(h_indices, weights=weights, k=1)[0]
        row = likelihood[h_index]
        o_index = rng.choices(range(n_outcomes), weights=list(row), k=1)[0]
        inner_total = 0.0
        for _ in range(inner_samples):
            h_inner = rng.choices(h_indices, weights=weights, k=1)[0]
            inner_total += likelihood[h_inner][o_index]
        p_o_hat = max(inner_total / inner_samples, 1e-12)
        total += math.log(max(row[o_index], 1e-12) / p_o_hat)
    return max(0.0, total / outer_samples)
