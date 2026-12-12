"""The simulated experiment executor.

The environment is the only component that can turn (hidden explanation,
experiment) into an observation. It uses the task's *true* likelihood model,
not the policy's model, so a policy with a wrong model really is wrong.

Nothing here runs a shell command, touches the filesystem or uses the network.
An "experiment" is a categorical draw from a table. That is a deliberate
restriction: the benchmark must not be able to execute arbitrary code on the
host.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from chaosmind.benchmark.task import Task


class EnvironmentError(RuntimeError):
    """Raised when an experiment cannot be executed."""


@dataclass(frozen=True, slots=True)
class Execution:
    """The result of executing one experiment."""

    experiment_id: str
    outcome: str
    outcome_index: int
    cost: float


class SyntheticEnvironment:
    """Categorical outcome simulator with a strict cost check."""

    def __init__(self, task: Task) -> None:
        self._task = task
        self._experiments = {experiment.id: i for i, experiment in enumerate(task.view.experiments)}
        self._truth = task.truth

    @property
    def task_id(self) -> str:
        return self._task.task_id

    def cost_of(self, experiment_id: str) -> float:
        try:
            return self._task.view.experiments[self._experiments[experiment_id]].cost
        except KeyError:
            raise EnvironmentError(f"unknown experiment {experiment_id!r}") from None

    def execute(self, experiment_id: str, rng: random.Random) -> Execution:
        """Draw one outcome for the hidden explanation."""
        try:
            e_index = self._experiments[experiment_id]
        except KeyError:
            raise EnvironmentError(f"unknown experiment {experiment_id!r}") from None
        row = self._truth.likelihood.row(self._truth.hypothesis_index, e_index)
        cumulative = []
        running = 0.0
        for value in row:
            running += value
            cumulative.append(running)
        draw = rng.random()
        o_index = 0
        while o_index < len(cumulative) - 1 and draw > cumulative[o_index]:
            o_index += 1
        outcomes = self._task.view.experiments[e_index].outcomes
        return Execution(
            experiment_id=experiment_id,
            outcome=outcomes[o_index],
            outcome_index=o_index,
            cost=self._task.view.experiments[e_index].cost,
        )
