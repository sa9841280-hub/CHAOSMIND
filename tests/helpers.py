"""Small builders for hand-written test tasks."""

from __future__ import annotations

from typing import Sequence

from chaosmind.benchmark.task import (
    Experiment,
    GroundTruth,
    Hypothesis,
    LikelihoodModel,
    PolicyView,
    Task,
    TaskConfig,
)


def make_view(
    likelihood: Sequence[Sequence[Sequence[float]]],
    costs: Sequence[float],
    prior: Sequence[float] | None = None,
    actions: Sequence[str] | None = None,
    fix_success: Sequence[Sequence[float]] | None = None,
) -> PolicyView:
    """Build a policy view from an explicit likelihood table.

    ``likelihood`` is indexed ``[hypothesis][experiment][outcome]``.
    """
    n_hypotheses = len(likelihood)
    n_experiments = len(likelihood[0])
    if prior is None:
        prior = [1.0 / n_hypotheses] * n_hypotheses
    if actions is None:
        actions = [f"fix{i}" for i in range(n_hypotheses)]
    if fix_success is None:
        fix_success = [[0.5] * n_hypotheses for _ in range(n_experiments)]
    hypotheses = tuple(
        Hypothesis(id=f"h{i}", label=f"h{i}", action=actions[i]) for i in range(n_hypotheses)
    )
    experiments = tuple(
        Experiment(
            id=f"e{i}",
            label=f"e{i}",
            cost=costs[i],
            outcomes=tuple(f"o{k}" for k in range(len(likelihood[0][i]))),
            fix_success=tuple(fix_success[i]),
        )
        for i in range(n_experiments)
    )
    return PolicyView(
        task_id="test-task",
        hypotheses=hypotheses,
        experiments=experiments,
        likelihood=LikelihoodModel(tuple(tuple(tuple(row) for row in h) for h in likelihood)),
        prior=tuple(prior),
    )


def make_task(
    view: PolicyView,
    truth_index: int = 0,
    split: str = "test",
    family: str = "test",
    seed: int = 1,
) -> Task:
    return Task(
        task_id=view.task_id,
        split=split,
        family=family,
        seed=seed,
        config=TaskConfig(2, 2, "flat", 0.0, 0.0, 0.0, 0.0, 0.0),
        view=view,
        truth=GroundTruth(
            hypothesis_id=view.hypotheses[truth_index].id,
            hypothesis_index=truth_index,
            action=view.hypotheses[truth_index].action,
            likelihood=view.likelihood,
        ),
    )


def perfect_test_view(costs: Sequence[float] = (1.0, 1.0)) -> PolicyView:
    """Two hypotheses and a test that separates them with probability one."""
    return make_view(
        [[[1.0, 0.0], [1.0, 0.0]], [[0.0, 1.0], [0.0, 1.0]]],
        costs=costs,
    )
