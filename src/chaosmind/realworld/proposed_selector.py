"""Proposed uncertainty-aware selector (Phase 2.6). Wraps eig_cost_aware and adds
abstention when evidence is insufficient. Does not modify the base harness.
"""

from __future__ import annotations

import copy
import random

from chaosmind.realworld.selector_harness import run_episode
from chaosmind.realworld.uncertainty import should_abstain, confidence, reference_completeness


def run_proposed(task, budget_fraction=0.35, seed=0):
    ep = run_episode(task, "eig_cost_aware", budget_fraction=budget_fraction, seed=seed)
    abstain = should_abstain(ep.final_posterior, ep.n_tests)
    return {
        "policy": "proposed_uncertainty_aware",
        "final_posterior": ep.final_posterior,
        "final_posterior_truth": ep.final_posterior_truth,
        "top1_correct": ep.top1_correct if not abstain else None,
        "n_tests": ep.n_tests,
        "cost_used": ep.total_cost,
        "abstain": abstain,
        "confidence": confidence(ep.final_posterior),
        "ref_completeness": reference_completeness(task),
    }
