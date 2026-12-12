"""Development-only selector harness for real-world (Defects4J) bugs.

Mirrors the Phase 1 synthetic harness but consumes real-world artifacts:
  - hypotheses  = candidate source classes (from the reference map)
  - tests      = test classes (from the reference map), with measured costs
  - likelihood = P(test fails | class is buggy) derived from the reference map
  - prior     = uniform (as specified in the protocol)
  - ground truth = the modified class (development bugs only; never evaluation)

The five pre-registered baselines are implemented here and only here:
  random, declared_order, greedy_fail, eig_cost_blind, eig_cost_aware.

No extra policies are added. Selection is deterministic given a seed.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from chaosmind.inference.eig import expected_information_gain
from chaosmind.reproducibility.seeding import derive_seed

EPSILON = 0.05  # P(fail | class not in candidate set) for a test


@dataclass
class RealWorldTask:
    bug_id: str
    hypotheses: List[str]  # qualified source class names
    tests: List[str]  # qualified test class names
    # likelihood[h_index][test_index] = probability test fails given hypothesis
    likelihood: List[List[float]]
    # cost per test (seconds)
    costs: List[float]
    prior: List[float]
    truth_index: int
    # declared order of tests (file/sorted order)
    declared_order: List[int] = field(default_factory=list)
    seed: int = 0


def build_task(
    bug_id: str,
    refmap: dict,
    costs: Dict[str, float],
    truth_class: str,
    seed: int = 0,
) -> RealWorldTask:
    # hypotheses = source classes that appear in at least one test's candidate set
    hyp_set: List[str] = []
    hyp_index: Dict[str, int] = {}
    for t, info in refmap["tests"].items():
        for c in info.get("candidates", []):
            if c not in hyp_index:
                hyp_index[c] = len(hyp_set)
                hyp_set.append(c)
    if truth_class not in hyp_index:
        hyp_index[truth_class] = len(hyp_set)
        hyp_set.append(truth_class)
    n_h = len(hyp_set)
    # tests = mapped test classes
    test_list = [t for t, info in refmap["tests"].items() if info.get("mapped")]
    test_index = {t: i for i, t in enumerate(test_list)}
    n_t = len(test_list)
    # likelihood
    L = [[EPSILON for _ in range(n_t)] for _ in range(n_h)]
    for ti, t in enumerate(test_list):
        for c in refmap["tests"][t].get("candidates", []):
            if c in hyp_index:
                L[hyp_index[c]][ti] = 1.0 - EPSILON
    # costs
    cost_list = []
    for t in test_list:
        cost_list.append(float(costs.get(t, 0.0)) or 0.0)
    # fill zero/missing costs with median
    nonzero = [c for c in cost_list if c > 0]
    median = sorted(nonzero)[len(nonzero) // 2] if nonzero else 1.0
    cost_list = [c if c > 0 else median for c in cost_list]
    prior = [1.0 / n_h] * n_h
    truth_idx = hyp_index[truth_class]
    declared = list(range(n_t))  # sorted test order = declared
    return RealWorldTask(
        bug_id=bug_id,
        hypotheses=hyp_set,
        tests=test_list,
        likelihood=L,
        costs=cost_list,
        prior=prior,
        truth_index=truth_idx,
        declared_order=declared,
        seed=seed,
    )


@dataclass
class Episode:
    bug_id: str
    policy: str
    seed: int
    selected: List[str] = field(default_factory=list)
    outcomes: List[str] = field(default_factory=list)
    total_cost: float = 0.0
    budget: float = 0.0
    final_posterior_truth: float = 0.0
    final_posterior: List[float] = field(default_factory=list)
    top1_correct: bool = False
    n_tests: int = 0
    selection_seconds: float = 0.0


def run_episode(task: RealWorldTask, policy: str, budget_fraction: float = 0.35, seed: int = 0) -> Episode:
    import time
    rng = random.Random(derive_seed(seed, policy, task.bug_id))
    ep_seed = derive_seed(task.seed, seed, policy, task.bug_id)
    rng_sel = random.Random(ep_seed)
    n_h = len(task.hypotheses)
    n_t = len(task.tests)
    budget = budget_fraction * sum(task.costs)
    posterior = list(task.prior)
    remaining = list(range(n_t))
    selected: List[str] = []
    outcomes: List[str] = []
    total_cost = 0.0
    t0 = time.time()
    # helper to get likelihood column
    def col(ti):
        return [task.likelihood[h][ti] for h in range(n_h)]
    # selection loop
    while remaining and total_cost < budget - 1e-12:
        affordable = [ti for ti in remaining if task.costs[ti] <= (budget - total_cost) + 1e-12]
        if not affordable:
            break
        # build context posterior for policies (already in posterior)
        if policy == "random":
            ti = rng_sel.choice(affordable)
        elif policy == "declared_order":
            # first affordable in declared order
            ti = None
            for cand in task.declared_order:
                if cand in affordable:
                    ti = cand
                    break
            if ti is None:
                ti = affordable[0]
        elif policy == "greedy_fail":
            # maximize P(fail | posterior) = sum_h p(h)*L[h][ti]
            best = None; bestscore = -1
            for cand in affordable:
                s = sum(posterior[h] * task.likelihood[h][cand] for h in range(n_h))
                if best is None or s > bestscore + 1e-12:
                    bestscore = s; best = cand
                elif abs(s - bestscore) <= 1e-12 and task.costs[cand] < task.costs[best]:
                    best = cand
            ti = best
        elif policy in ("eig_cost_blind", "eig_cost_aware"):
            best = None; bestscore = -1
            for cand in affordable:
                Lcol = col(cand)
                rows = [[task.likelihood[h][cand], 1.0 - task.likelihood[h][cand]] for h in range(n_h)]
                eig = expected_information_gain(posterior, rows)
                score = eig if policy == "eig_cost_blind" else eig / max(task.costs[cand], 1e-6)
                if best is None or score > bestscore + 1e-12:
                    bestscore = score; best = cand
                elif abs(score - bestscore) <= 1e-12 and policy == "eig_cost_aware" and task.costs[cand] < task.costs[best]:
                    best = cand
            ti = best
        else:
            raise ValueError(policy)
        # run test ti: outcome determined by ground truth
        p_fail = task.likelihood[task.truth_index][ti]
        # deterministic: fail if p_fail >= 0.5
        failed = p_fail >= 0.5
        outcome = "fail" if failed else "pass"
        # update posterior
        # P(outcome | h) = L[h][ti] if fail else 1-L[h][ti]
        new_post = []
        for h in range(n_h):
            lik = task.likelihood[h][ti] if failed else (1.0 - task.likelihood[h][ti])
            new_post.append(posterior[h] * lik)
        s = sum(new_post)
        if s > 0:
            posterior = [v / s for v in new_post]
        else:
            posterior = list(posterior)
        selected.append(task.tests[ti])
        outcomes.append(outcome)
        total_cost += task.costs[ti]
        remaining.remove(ti)
    sel_seconds = time.time() - t0
    truth_mass = posterior[task.truth_index]
    top1 = max(range(n_h), key=lambda i: posterior[i]) == task.truth_index
    final_posterior = list(posterior)
    ep = Episode(
        bug_id=task.bug_id,
        policy=policy,
        seed=seed,
        selected=selected,
        outcomes=outcomes,
        total_cost=total_cost,
        budget=budget,
        final_posterior_truth=truth_mass,
        final_posterior=final_posterior,
        top1_correct=top1,
        n_tests=len(selected),
        selection_seconds=sel_seconds,
    )
    return ep


def run_calibration(task: RealWorldTask, budget_fraction: float = 0.35, seed: int = 0) -> List[Episode]:
    policies = ["random", "declared_order", "greedy_fail", "eig_cost_blind", "eig_cost_aware"]
    out = []
    for pol in policies:
        out.append(run_episode(task, pol, budget_fraction=budget_fraction, seed=seed))
    return out
