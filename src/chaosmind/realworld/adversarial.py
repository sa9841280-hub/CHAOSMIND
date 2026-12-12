"""Adversarial validation of the selector under development-only perturbations.

Perturbs the reference map and likelihood assumptions and measures the effect
on posterior calibration and diagnosis accuracy. No evaluation data is used.
"""

from __future__ import annotations

import random
from typing import Dict, List

from chaosmind.realworld.selector_harness import RealWorldTask, run_episode


def perturb_reference_map(task: RealWorldTask, mode: str, rng: random.Random) -> RealWorldTask:
    """Return a copy of the task with the reference map perturbed.

    Modes:
      - missing: drop 30% of test->class edges (set likelihood to epsilon)
      - wrong: swap 20% of edges to a random other hypothesis
      - ambiguous: for 40% of tests, add 3 extra candidate classes
      - misleading_name: replace 10% of tests' candidate with a same-named distractor
      - incomplete: keep only 50% of tests
      - noisy_outcome: handled in run (flip 10% of outcomes)
    """
    import copy
    t = copy.deepcopy(task)
    n_h = len(t.hypotheses)
    n_t = len(t.tests)
    if mode == "missing":
        for ti in range(n_t):
            if rng.random() < 0.3:
                for h in range(n_h):
                    t.likelihood[h][ti] = 0.05
    elif mode == "wrong":
        for ti in range(n_t):
            if rng.random() < 0.2:
                # pick a random hypothesis and move the edge there
                newh = rng.randrange(n_h)
                for h in range(n_h):
                    t.likelihood[h][ti] = 0.05
                t.likelihood[newh][ti] = 0.95
    elif mode == "ambiguous":
        for ti in range(n_t):
            if rng.random() < 0.4:
                for _ in range(3):
                    h = rng.randrange(n_h)
                    t.likelihood[h][ti] = max(t.likelihood[h][ti], 0.5)
    elif mode == "misleading_name":
        for ti in range(n_t):
            if rng.random() < 0.1:
                # replace candidate set with a single random class
                for h in range(n_h):
                    t.likelihood[h][ti] = 0.05
                t.likelihood[rng.randrange(n_h)][ti] = 0.95
    elif mode == "incomplete":
        # drop half the tests
        keep = [i for i in range(n_t) if rng.random() < 0.5]
        if not keep:
            keep = [0]
        t.tests = [t.tests[i] for i in keep]
        t.costs = [t.costs[i] for i in keep]
        t.likelihood = [[t.likelihood[h][i] for i in keep] for h in range(n_h)]
        t.declared_order = list(range(len(keep)))
    return t


def run_adversarial(task: RealWorldTask, modes: List[str], seed: int = 0) -> List[dict]:
    rng = random.Random(seed)
    out = []
    for mode in modes:
        pt = perturb_reference_map(task, mode, rng)
        ep = run_episode(pt, "eig_cost_aware", budget_fraction=0.35, seed=seed)
        out.append({
            "mode": mode,
            "n_tests": len(pt.tests),
            "n_hypotheses": len(pt.hypotheses),
            "truth_mass": ep.final_posterior_truth,
            "top1": ep.top1_correct,
            "n_selected": ep.n_tests,
        })
    return out
