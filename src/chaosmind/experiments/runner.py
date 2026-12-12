"""One episode: run a policy against a task until it stops.

The loop enforces the budget, records every step, and stops on a rule the
policy cannot see or influence. The stopping rule uses only observable
quantities: the posterior mass of the currently most probable explanation must
reach ``delta``. Whether that explanation is the true one is measured after the
run, by the evaluator, and never inside the loop.
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass
from typing import Sequence

from chaosmind.benchmark.task import Task
from chaosmind.experiments.environment import EnvironmentError, SyntheticEnvironment
from chaosmind.hypotheses.posterior import entropy, posterior_update
from chaosmind.inference.eig import expected_information_gain
from chaosmind.policies.base import Observation, Policy, PolicyError, SelectionContext

DEFAULT_MAX_STEPS = 40
"""Hard cap on experiments per episode, independent of the cost budget."""

STOP_REASONS = (
    "threshold",
    "prior_threshold",
    "budget",
    "max_steps",
    "no_experiments",
)


@dataclass(frozen=True, slots=True)
class Step:
    """One completed experiment and the state change it caused."""

    step: int
    experiment_id: str
    cost: float
    outcome: str
    outcome_index: int
    entropy_before: float
    entropy_after: float
    predicted_eig: float
    """EIG of this experiment under the policy's own model, before the observation."""
    predicted_eig_true_model: float
    """EIG of the same experiment under the true generative model."""
    realised_reduction: float
    """Observed H(before) - H(after) for this step."""
    selection_seconds: float
    posterior_after: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class Episode:
    """The full record of one policy run on one task."""

    task_id: str
    policy: str
    budget_level: str
    budget: float
    seed: int
    delta: float
    steps: tuple[Step, ...]
    stop_reason: str
    final_posterior: tuple[float, ...]
    final_diagnosis: str
    final_action: str
    total_experiment_cost: float
    total_selection_seconds: float
    correct: bool
    solution_correct: bool
    posterior_on_truth: float
    n_to_true_delta: int | None
    cost_to_true_delta: float | None
    policy_order: tuple[str, ...] | None = None
    """The order a non-adaptive policy planned to use, when it declares one."""

    @property
    def n_experiments(self) -> int:
        return len(self.steps)

    @property
    def experiment_ids(self) -> tuple[str, ...]:
        return tuple(step.experiment_id for step in self.steps)

    @property
    def outcomes(self) -> tuple[str, ...]:
        return tuple(step.outcome for step in self.steps)

    @property
    def predicted_eig(self) -> float:
        return sum(step.predicted_eig for step in self.steps)

    @property
    def realised_reduction(self) -> float:
        return sum(step.realised_reduction for step in self.steps)


def _argmax(values: Sequence[float]) -> int:
    best = 0
    for index, value in enumerate(values):
        if value > values[best]:
            best = index
    return best


def _policy_model_columns(task: Task, e_index: int) -> list[list[float]]:
    return [
        list(task.view.likelihood.row(h_index, e_index))
        for h_index in range(len(task.view.hypotheses))
    ]


def _true_model_columns(task: Task, e_index: int) -> list[list[float]]:
    return [
        list(task.truth.likelihood.row(h_index, e_index))
        for h_index in range(len(task.view.hypotheses))
    ]


def run_episode(
    task: Task,
    policy: Policy,
    budget: float,
    delta: float,
    seed: int,
    budget_level: str = "custom",
    max_steps: int = DEFAULT_MAX_STEPS,
) -> Episode:
    """Run one policy on one task with a fixed budget and seed."""
    if budget < 0.0:
        raise ValueError("budget must be non-negative")
    if not 0.0 < delta <= 1.0:
        raise ValueError("delta must lie in (0, 1]")

    view = task.view
    n_hypotheses = len(view.hypotheses)
    truth_likelihood = task.truth.likelihood
    environment = SyntheticEnvironment(task)

    # One stream per episode. Choices affect which draws are consumed, so the
    # policy does change the outcome sequence; the seed makes the whole episode
    # reproducible for a given policy.
    rng = random.Random(seed)

    # A policy that plans its whole order up front declares it so that the
    # episode trace records what was actually planned, not only what was run.
    policy_order: tuple[str, ...] | None = None
    if getattr(policy, "records_order", False):
        policy_order = tuple(policy.planned_order(view, seed))

    posterior = tuple(view.prior)
    remaining = [experiment.id for experiment in view.experiments]
    history: list[Observation] = []
    steps: list[Step] = []
    spent = 0.0
    selection_seconds = 0.0

    if max(posterior) >= delta - 1e-12:
        stop_reason = "prior_threshold"
    else:
        stop_reason = "max_steps"
        while True:
            affordable = [
                experiment_id
                for experiment_id in remaining
                if view.experiment(experiment_id).cost <= budget - spent + 1e-12
            ]
            if not affordable:
                stop_reason = "budget" if remaining else "no_experiments"
                break
            if len(steps) >= max_steps:
                stop_reason = "max_steps"
                break

            context = SelectionContext(
                step=len(steps),
                view=view,
                posterior=posterior,
                history=tuple(history),
                remaining=tuple(remaining),
                remaining_budget=budget - spent,
                rng=rng,
                seed=seed,
            )
            started = time.perf_counter()
            selected = policy.select(context)
            step_seconds = time.perf_counter() - started
            selection_seconds += step_seconds

            if selected not in affordable:
                raise PolicyError(
                    f"{policy.name} selected {selected!r}, which is not affordable "
                    f"(remaining budget {budget - spent:.4f})"
                )
            e_index = context.experiment_index(selected)

            entropy_before = entropy(posterior)
            predicted = expected_information_gain(
                posterior, _policy_model_columns(task, e_index)
            )
            predicted_true = expected_information_gain(
                posterior, _true_model_columns(task, e_index)
            )

            try:
                execution = environment.execute(selected, rng)
            except EnvironmentError as error:  # pragma: no cover - defensive
                raise PolicyError(f"environment failed: {error}") from error

            likelihood_column = tuple(
                truth_likelihood.p(h_index, e_index, execution.outcome_index)
                for h_index in range(n_hypotheses)
            )
            posterior = posterior_update(posterior, likelihood_column)
            entropy_after = entropy(posterior)

            steps.append(
                Step(
                    step=len(steps),
                    experiment_id=selected,
                    cost=execution.cost,
                    outcome=execution.outcome,
                    outcome_index=execution.outcome_index,
                    entropy_before=entropy_before,
                    entropy_after=entropy_after,
                    predicted_eig=predicted,
                    predicted_eig_true_model=predicted_true,
                    realised_reduction=max(0.0, entropy_before - entropy_after),
                    selection_seconds=step_seconds,
                    posterior_after=posterior,
                )
            )
            history.append(
                Observation(
                    experiment_id=selected,
                    cost=execution.cost,
                    outcome=execution.outcome,
                    outcome_index=execution.outcome_index,
                    entropy_before=entropy_before,
                    entropy_after=entropy_after,
                )
            )
            remaining.remove(selected)
            spent += execution.cost

            if max(posterior) >= delta - 1e-12:
                stop_reason = "threshold"
                break

    final_index = _argmax(posterior)
    final_action = view.hypotheses[final_index].action
    truth_index = task.truth.hypothesis_index

    n_to_true_delta = None
    cost_to_true_delta = None
    running_cost = 0.0
    for step in steps:
        running_cost += step.cost
        if step.posterior_after[truth_index] >= delta - 1e-12:
            n_to_true_delta = step.step + 1
            cost_to_true_delta = running_cost
            break

    return Episode(
        task_id=task.task_id,
        policy=policy.name,
        budget_level=budget_level,
        budget=budget,
        seed=seed,
        delta=delta,
        steps=tuple(steps),
        stop_reason=stop_reason,
        final_posterior=posterior,
        final_diagnosis=view.hypotheses[final_index].id,
        final_action=final_action,
        total_experiment_cost=spent,
        total_selection_seconds=selection_seconds,
        correct=final_index == truth_index,
        solution_correct=final_action == task.truth.action,
        posterior_on_truth=posterior[truth_index],
        n_to_true_delta=n_to_true_delta,
        cost_to_true_delta=cost_to_true_delta,
        policy_order=policy_order,
    )
