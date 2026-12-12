"""Per-run records.

A ``RunRecord`` is the row that is written to ``runs.csv`` and to
``runs.json``. It holds only what the evaluator measured after the episode
ended, plus the episode's own trace. Nothing here influences a policy.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from chaosmind.benchmark.task import Task
from chaosmind.experiments.runner import Episode

CSV_COLUMNS: tuple[str, ...] = (
    "run_id",
    "task_id",
    "split",
    "family",
    "policy",
    "budget_level",
    "budget",
    "seed",
    "n_experiments",
    "total_experiment_cost",
    "selection_seconds",
    "stop_reason",
    "correct",
    "solution_correct",
    "posterior_on_truth",
    "n_to_true_delta",
    "cost_to_true_delta",
    "predicted_eig",
    "realised_reduction",
    "final_diagnosis",
    "experiments",
    "outcomes",
    "declared_order",
    "error",
)


@dataclass(frozen=True, slots=True)
class RunRecord:
    run_id: str
    task_id: str
    split: str
    family: str
    policy: str
    budget_level: str
    budget: float
    seed: int
    n_experiments: int
    total_experiment_cost: float
    selection_seconds: float
    stop_reason: str
    correct: bool
    solution_correct: bool
    posterior_on_truth: float
    n_to_true_delta: int | None
    cost_to_true_delta: float | None
    predicted_eig: float
    realised_reduction: float
    final_diagnosis: str
    experiments: str
    outcomes: str
    error: str | None = None
    declared_order: str = ""
    """The order a non-adaptive policy planned. Empty for adaptive policies."""

    def to_row(self) -> dict[str, Any]:
        return asdict(self)


def record_from_episode(run_id: str, task: Task, episode: Episode) -> RunRecord:
    return RunRecord(
        run_id=run_id,
        task_id=task.task_id,
        split=task.split,
        family=task.family,
        policy=episode.policy,
        budget_level=episode.budget_level,
        budget=episode.budget,
        seed=episode.seed,
        n_experiments=episode.n_experiments,
        total_experiment_cost=episode.total_experiment_cost,
        selection_seconds=episode.total_selection_seconds,
        stop_reason=episode.stop_reason,
        correct=episode.correct,
        solution_correct=episode.solution_correct,
        posterior_on_truth=episode.posterior_on_truth,
        n_to_true_delta=episode.n_to_true_delta,
        cost_to_true_delta=episode.cost_to_true_delta,
        predicted_eig=episode.predicted_eig,
        realised_reduction=episode.realised_reduction,
        final_diagnosis=episode.final_diagnosis,
        experiments=">".join(episode.experiment_ids),
        outcomes=">".join(episode.outcomes),
        declared_order=">".join(episode.policy_order or ()),
    )


def failed_record(
    run_id: str, task: Task, policy: str, budget_level: str, budget: float, seed: int, error: str
) -> RunRecord:
    """A failed run is kept, marked as an error, and never quietly dropped."""
    return RunRecord(
        run_id=run_id,
        task_id=task.task_id,
        split=task.split,
        family=task.family,
        policy=policy,
        budget_level=budget_level,
        budget=budget,
        seed=seed,
        n_experiments=0,
        total_experiment_cost=0.0,
        selection_seconds=0.0,
        stop_reason="error",
        correct=False,
        solution_correct=False,
        posterior_on_truth=0.0,
        n_to_true_delta=None,
        cost_to_true_delta=None,
        predicted_eig=0.0,
        realised_reduction=0.0,
        final_diagnosis="",
        experiments="",
        outcomes="",
        error=error,
    )
