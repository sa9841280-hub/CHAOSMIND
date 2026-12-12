"""Deterministic generation of the synthetic software-diagnosis tasks.

A task is a small closed-universe diagnosis problem:

* a finite set of competing explanations, one of which is true;
* a finite set of executable experiments with different costs;
* for each (explanation, experiment) pair a categorical outcome distribution;
* outcome noise, controlled by ``TaskConfig.noise``;
* a probability that two explanations cannot be separated by one experiment,
  controlled by ``TaskConfig.difficulty``;
* a probability that the policy's likelihood model is wrong, controlled by
  ``TaskConfig.model_error``;
* a probability that the policy's prior is wrong about how the world picks
  causes, controlled by ``TaskConfig.prior_misspecification``.

Every task is a pure function of its seed and configuration. The same seed
always produces the same task, on any machine, with no network access.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, replace
from typing import Sequence

from chaosmind.benchmark.task import (
    Experiment,
    GroundTruth,
    Hypothesis,
    LikelihoodModel,
    PolicyView,
    Task,
    TaskConfig,
    TaskDefinitionError,
)

BENCHMARK_SEED = 20260101
"""Master seed of the shipped benchmark. Changing it changes every task."""

DEFAULT_BUDGET_LEVELS: dict[str, float] = {
    "low": 0.15,
    "medium": 0.35,
    "high": 0.65,
}
"""Budget levels, as fractions of the cost of running *every* experiment once.

A fraction of 1.0 would let every policy run the whole set, and the policies
would then differ only in the order of the runs, so the benchmark would saturate.
The three levels chosen here are 15%, 35% and 65% of the full cost. The
fraction is applied per task, so budgets stay matched across policies within a
task and comparable across tasks with different cost spreads.

These values were chosen on the development split during the pilot, before the
held-out evaluation was run. The pilot used mean-cost multiples instead (2, 6,
15 times the mean cost); the highest of those exceeded the total cost of the
whole task, so no policy could be distinguished at that level.
"""

DEFAULT_DELTA = 0.8
"""Confidence threshold on the posterior mass of the accepted explanation.

0.8 rather than 0.9: the pilot on the development split showed that with up to
twelve explanations and outcome noise, a 0.9 threshold is unreachable on most
tasks, which would make the stopping rule dead rather than strict.
"""


# --------------------------------------------------------------------------
# Task families
# --------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Family:
    name: str
    config: TaskConfig
    description: str


FAMILIES: tuple[Family, ...] = (
    Family(
        "easy",
        TaskConfig(4, 4, "flat", 0.0, 0.0, 0.0, 0.0, 0.0),
        "Four explanations, four experiments, no noise, equal costs.",
    ),
    Family(
        "balanced",
        TaskConfig(6, 6, "flat", 0.5, 0.05, 0.2, 0.0, 0.0),
        "The default case: mild noise, mild cost spread, mild ambiguity.",
    ),
    Family(
        "many-hypotheses",
        TaskConfig(12, 8, "flat", 0.5, 0.05, 0.3, 0.0, 0.0),
        "Twelve explanations: closer to a real bug triage list.",
    ),
    Family(
        "skewed-prior",
        TaskConfig(8, 6, "skewed", 0.5, 0.05, 0.2, 0.0, 0.5),
        "A decaying prior, misspecified in half the runs.",
    ),
    Family(
        "spiky-prior",
        TaskConfig(8, 6, "spiky", 0.5, 0.05, 0.2, 0.0, 0.5),
        "One explanation holds most prior mass, often wrongly.",
    ),
    Family(
        "noisy",
        TaskConfig(8, 6, "flat", 0.5, 0.25, 0.2, 0.0, 0.0),
        "Large outcome noise. Information is partly destroyed.",
    ),
    Family(
        "very-noisy",
        TaskConfig(6, 6, "flat", 0.5, 0.35, 0.2, 0.0, 0.0),
        "Noise close to the discrimination limit.",
    ),
    Family(
        "flat-cost",
        TaskConfig(8, 8, "flat", 0.0, 0.05, 0.3, 0.0, 0.0),
        "Every experiment costs the same: cost-awareness should not matter.",
    ),
    Family(
        "high-cost-spread",
        TaskConfig(8, 8, "flat", 1.0, 0.05, 0.3, 0.0, 0.0),
        "Costs differ by an order of magnitude.",
    ),
    Family(
        "model-error",
        TaskConfig(8, 6, "flat", 0.5, 0.05, 0.2, 0.2, 0.0),
        "The policy's likelihood model is wrong for 20% of entries.",
    ),
    Family(
        "hard",
        TaskConfig(12, 6, "flat", 0.8, 0.15, 0.4, 0.1, 0.0),
        "Large set, strong ambiguity, some model error.",
    ),
    Family(
        "many-experiments",
        TaskConfig(6, 12, "skewed", 0.8, 0.1, 0.3, 0.0, 0.5),
        "Many cheap and expensive alternatives to choose from.",
    ),
)


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------


def _prior_weights(kind: str, n: int, rng: random.Random) -> list[float]:
    if kind == "flat":
        weights = [1.0] * n
    elif kind == "skewed":
        weights = [0.6**i for i in range(n)]
    elif kind == "spiky":
        weights = [max(0.8, 0.0)] * n
        weights = [0.8] + [0.2 / max(1, n - 1)] * (n - 1)
    else:
        raise ValueError(f"unknown prior kind {kind!r}")
    rng.shuffle(weights)
    total = math.fsum(weights)
    return [value / total for value in weights]


def _costs(n: int, heterogeneity: float, rng: random.Random) -> list[float]:
    """Log-normal costs with a spread controlled by ``heterogeneity``."""
    if heterogeneity <= 0.0:
        return [1.0] * n
    sigma = 0.9 * heterogeneity
    raw = [math.exp(rng.gauss(0.0, sigma)) for _ in range(n)]
    # Keep the mean near 1.0 so budgets stay comparable across families.
    mean = math.fsum(raw) / len(raw)
    return [round(value / mean, 4) for value in raw]


def _outcome_labels(count: int) -> tuple[str, ...]:
    return tuple(f"o{index}" for index in range(count))


def _signature_table(
    n_hypotheses: int,
    outcome_counts: Sequence[int],
    difficulty: float,
    rng: random.Random,
) -> list[list[int]]:
    """Assign each hypothesis a deterministic signature outcome per experiment.

    The baseline assignment is the mixed-radix code of the hypothesis index, so
    every hypothesis has a distinct joint signature whenever the outcome
    capacity allows it. ``difficulty`` then merges some signature digits, which
    makes individual experiments less discriminating. Merges are undone if they
    would make two hypotheses permanently indistinguishable.
    """
    capacity = 1
    for count in outcome_counts:
        capacity *= count
    if capacity < n_hypotheses:
        raise TaskDefinitionError(
            f"outcome capacity {capacity} cannot separate {n_hypotheses} hypotheses"
        )

    signatures: list[list[int]] = []
    for h_index in range(n_hypotheses):
        remainder = h_index
        row = []
        for count in outcome_counts:
            row.append(remainder % count)
            remainder //= count
        signatures.append(row)

    # Apply merges: each merged experiment maps digit d -> min(d, groups - 1).
    merge_groups: list[int | None] = [None] * len(outcome_counts)
    for e_index, count in enumerate(outcome_counts):
        if count > 2 and rng.random() < difficulty:
            merge_groups[e_index] = 2

    def apply(merges: list[int | None]) -> list[list[int]]:
        result = []
        for row in signatures:
            new_row = []
            for e_index, value in enumerate(row):
                groups = merges[e_index]
                new_row.append(value if groups is None else min(value, groups - 1))
            result.append(new_row)
        return result

    merges = list(merge_groups)
    current = apply(merges)
    for e_index in reversed(range(len(merges))):
        if len({tuple(row) for row in current}) == n_hypotheses:
            break
        if merges[e_index] is not None:
            merges[e_index] = None
            current = apply(merges)
    if len({tuple(row) for row in current}) != n_hypotheses:
        raise TaskDefinitionError("could not build a separable signature table")

    # Without these two permutations the signature table would be identical for
    # every seed inside a family, and two tasks would differ only in cost and
    # prior. Shuffling which hypothesis gets which code, and which outcome label
    # carries which code, makes the likelihood table seed-dependent while
    # keeping the structure (and the separability) intact.
    order = list(range(n_hypotheses))
    rng.shuffle(order)
    current = [current[index] for index in order]
    for e_index, count in enumerate(outcome_counts):
        if count > 1:
            labels = list(range(count))
            rng.shuffle(labels)
            for row in current:
                row[e_index] = labels[row[e_index]]
    return current


def _build_likelihood(
    signatures: Sequence[Sequence[int]],
    outcome_counts: Sequence[int],
    noise: float,
    rng: random.Random,
) -> LikelihoodModel:
    rows = []
    for h_index, signature in enumerate(signatures):
        by_experiment = []
        for e_index, count in enumerate(outcome_counts):
            if count == 1:
                row = (1.0,)
            else:
                true_index = signature[e_index]
                others = [index for index in range(count) if index != true_index]
                probability_true = 1.0 - noise
                spill = noise / len(others)
                row = tuple(
                    probability_true if index == true_index else spill for index in range(count)
                )
            normalised = _normalise(row)
            by_experiment.append(normalised)
        rows.append(tuple(by_experiment))
    return LikelihoodModel(tuple(rows))


def _normalise(values: Sequence[float]) -> tuple[float, ...]:
    total = math.fsum(values)
    if total <= 0.0:
        raise TaskDefinitionError("cannot normalise an all-zero distribution")
    return tuple(value / total for value in values)


def _perturb(
    model: LikelihoodModel,
    outcome_counts: Sequence[int],
    rate: float,
    rng: random.Random,
) -> LikelihoodModel:
    """Corrupt a fraction of the likelihood entries, keeping rows valid."""
    if rate <= 0.0:
        return model
    rows = []
    for h_index, by_experiment in enumerate(model.probs):
        new_experiments = []
        for e_index, row in enumerate(by_experiment):
            count = len(row)
            if count > 1 and rng.random() < rate:
                # Move most of the mass to another outcome: a wrong model, not noise.
                target = rng.randrange(count)
                new_row = [0.05 / max(1, count - 1)] * count
                new_row[target] = 0.95
                new_experiments.append(_normalise(new_row))
            else:
                new_experiments.append(row)
        rows.append(tuple(new_experiments))
    return LikelihoodModel(tuple(rows))


def _fix_success(
    costs: Sequence[float], n_hypotheses: int, rng: random.Random
) -> list[tuple[float, ...]]:
    """Higher-cost experiments are assumed more likely to resolve the failure.

    This is deliberately a *plausible but naive* action model: it gives the
    greedy-fix baseline a real signal, while ignoring what the experiment would
    teach us. Costs are normalised inside the family, so the mapping does not
    depend on absolute units.
    """
    low = min(costs)
    high = max(costs)
    span = high - low
    table = []
    for cost in costs:
        position = 0.5 if span <= 0.0 else (cost - low) / span
        base = 0.05 + 0.85 * position
        row = []
        for _ in range(n_hypotheses):
            jitter = rng.uniform(-0.1, 0.1)
            row.append(min(0.98, max(0.02, base + jitter)))
        table.append(tuple(row))
    return table


def _action_map(n_hypotheses: int, rng: random.Random) -> list[str]:
    """Group hypotheses into actions. About half the pairs share a fix."""
    labels = []
    for h_index in range(n_hypotheses):
        labels.append(f"fix{h_index // 2:02d}")
    rng.shuffle(labels)
    return labels


# --------------------------------------------------------------------------
# Public generation API
# --------------------------------------------------------------------------


def make_task(
    family: Family,
    split: str,
    index: int,
    seed: int,
) -> Task:
    """Build one task from a family definition and a seed. Fully deterministic."""
    config = family.config
    task_id = f"{split}-{family.name}-{index:02d}"
    rng = random.Random(seed)

    n_h = config.n_hypotheses
    n_e = config.n_experiments

    outcome_counts: list[int] = []
    for _ in range(n_e):
        count = 2 if n_h >= 8 else 3
        if n_h >= 12 and rng.random() < 0.3:
            count = 4
        if n_h > 1:
            # Make sure the joint capacity can cover the hypothesis set.
            capacity = 1
            for existing in outcome_counts:
                capacity *= existing
            needed = max(2, math.ceil(n_h ** (1.0 / max(1, n_e - len(outcome_counts)))))
            count = max(count, min(4, needed))
        outcome_counts.append(count)

    # Guarantee enough capacity by widening outcomes from the first experiment.
    while True:
        capacity = 1
        for count in outcome_counts:
            capacity *= count
        if capacity >= n_h:
            break
        for e_index in range(len(outcome_counts)):
            if outcome_counts[e_index] < 4:
                outcome_counts[e_index] += 1
                break
        else:  # pragma: no cover - cannot happen with max outcome count 4
            raise TaskDefinitionError("cannot build sufficient outcome capacity")

    uninformative = set(range(config.uninformative)) if config.uninformative else set()

    signatures = _signature_table(n_h, outcome_counts, config.difficulty, rng)
    for e_index in uninformative:
        for row in signatures:
            row[e_index] = 0

    likelihood = _build_likelihood(signatures, outcome_counts, config.noise, rng)
    policy_likelihood = _perturb(likelihood, outcome_counts, config.model_error, rng)

    costs = _costs(n_e, config.cost_heterogeneity, rng)
    fix_success = _fix_success(costs, n_h, rng)
    actions = _action_map(n_h, rng)

    hypotheses = tuple(
        Hypothesis(id=f"h{h_index:02d}", label=f"explanation {h_index}", action=actions[h_index])
        for h_index in range(n_h)
    )
    experiments = tuple(
        Experiment(
            id=f"e{e_index:02d}",
            label=f"experiment {e_index}",
            cost=costs[e_index],
            outcomes=_outcome_labels(outcome_counts[e_index]),
            fix_success=fix_success[e_index],
        )
        for e_index in range(n_e)
    )

    prior = _prior_weights(config.prior_kind, n_h, rng)
    # The world samples the true cause from its own distribution, which may
    # differ from the prior handed to the policy.
    truth_weights = [
        (1.0 - config.prior_misspecification) * p + config.prior_misspecification * (1.0 / n_h)
        for p in prior
    ]
    truth_index = rng.choices(range(n_h), weights=truth_weights, k=1)[0]

    view = PolicyView(
        task_id=task_id,
        hypotheses=hypotheses,
        experiments=experiments,
        likelihood=policy_likelihood,
        prior=tuple(prior),
    )
    truth = GroundTruth(
        hypothesis_id=hypotheses[truth_index].id,
        hypothesis_index=truth_index,
        action=hypotheses[truth_index].action,
        likelihood=likelihood,
    )
    task = Task(
        task_id=task_id,
        split=split,
        family=family.name,
        seed=seed,
        config=config,
        view=view,
        truth=truth,
    )
    task.check_isolation()
    return task


def build_tasks(split: str, per_family: int, master_seed: int = BENCHMARK_SEED) -> tuple[Task, ...]:
    """Build ``per_family`` tasks for every family in a split."""
    split_offset = 1 if split == "dev" else 2
    tasks = []
    for family_index, family in enumerate(FAMILIES):
        for index in range(per_family):
            seed = master_seed * 1000 + split_offset * 10_000 + family_index * 100 + index
            tasks.append(make_task(family, split, index, seed))
    return tuple(tasks)


def build_benchmark(master_seed: int = BENCHMARK_SEED) -> dict[str, tuple[Task, ...]]:
    """The shipped benchmark: 24 dev tasks and 24 held-out tasks."""
    return {
        "dev": build_tasks("dev", per_family=2, master_seed=master_seed),
        "eval": build_tasks("eval", per_family=2, master_seed=master_seed),
    }


def build_edge_case_tasks(master_seed: int = BENCHMARK_SEED + 7) -> tuple[Task, ...]:
    """Degenerate tasks used by the test suite, not by the main benchmark."""
    cases = (
        Family(
            "edge-uninformative",
            TaskConfig(4, 3, "flat", 0.0, 0.0, 0.0, 0.0, 0.0, uninformative=3),
            "Every experiment returns the same outcome: nothing can be learned.",
        ),
        Family(
            "edge-max-noise",
            TaskConfig(2, 2, "flat", 0.0, 2.0 / 3.0, 0.0, 0.0, 0.0),
            "Two hypotheses, three outcomes, maximum noise: the rows are uniform.",
        ),
        Family(
            "edge-tiny-prior",
            TaskConfig(5, 4, "spiky", 0.0, 0.0, 0.0, 0.0, 0.0),
            "One hypothesis holds most prior mass.",
        ),
    )
    tasks = []
    for index, family in enumerate(cases):
        tasks.append(make_task(family, "edge", index, master_seed + index))
    return tuple(tasks)


def task_cost_summary(task: Task) -> dict[str, float]:
    costs = [experiment.cost for experiment in task.view.experiments]
    ordered = sorted(costs)
    return {
        "min_cost": ordered[0],
        "max_cost": ordered[-1],
        "mean_cost": math.fsum(costs) / len(costs),
        "total_cost": math.fsum(costs),
        "median_cost": ordered[len(ordered) // 2],
    }


def budget_for(task: Task, level: str, levels: dict[str, float] | None = None) -> float:
    """Budget in cost units: a fraction of the cost of running every experiment once."""
    scale = (levels or DEFAULT_BUDGET_LEVELS).get(level)
    if scale is None:
        raise ValueError(f"unknown budget level {level!r}")
    if not 0.0 < scale <= 1.0:
        raise ValueError(f"budget fraction for {level!r} must lie in (0, 1]")
    total_cost = task_cost_summary(task)["total_cost"]
    return round(scale * total_cost, 6)
