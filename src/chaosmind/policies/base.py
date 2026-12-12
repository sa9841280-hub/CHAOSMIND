"""The selection-policy interface and the context a policy receives.

A policy is stateless: everything it can use arrives in ``SelectionContext``.
That makes two properties easy to check. First, every policy sees exactly the
same information. Second, no policy can carry hidden state from a previous
task or read the hidden explanation, because neither is reachable from the
context.
"""

from __future__ import annotations

import random
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Sequence

from chaosmind.benchmark.task import PolicyView


class PolicyError(RuntimeError):
    """Raised when a policy breaks the contract of the interface."""


@dataclass(frozen=True, slots=True)
class Observation:
    """One completed experiment, as the policy is allowed to see it."""

    experiment_id: str
    cost: float
    outcome: str
    outcome_index: int
    entropy_before: float
    entropy_after: float


@dataclass(frozen=True, slots=True)
class SelectionContext:
    """Everything a policy may use to choose the next experiment."""

    step: int
    view: PolicyView
    posterior: tuple[float, ...]
    history: tuple[Observation, ...]
    remaining: tuple[str, ...]
    remaining_budget: float
    rng: random.Random
    seed: int = 0
    """The episode seed. A policy may derive its own private stream from it.

    A policy that needs randomness should derive a separate ``random.Random``
    from this value instead of drawing from ``rng``: ``rng`` also feeds the
    simulated environment, so consuming it would change the observed outcomes
    and make two policies incomparable on the same seed.
    """

    def affordable(self) -> tuple[str, ...]:
        """Remaining experiments whose cost fits in the remaining budget."""
        return tuple(
            experiment_id
            for experiment_id in self.remaining
            if self.view.experiment(experiment_id).cost <= self.remaining_budget + 1e-12
        )

    def experiment_index(self, experiment_id: str) -> int:
        for index, experiment in enumerate(self.view.experiments):
            if experiment.id == experiment_id:
                return index
        raise PolicyError(f"unknown experiment {experiment_id!r}")

    def likelihood_columns(self, experiment_id: str) -> tuple[tuple[float, ...], ...]:
        """The policy's model of P(outcome | hypothesis) for one experiment."""
        e_index = self.experiment_index(experiment_id)
        return tuple(
            self.view.likelihood.row(h_index, e_index)
            for h_index in range(len(self.view.hypotheses))
        )


class Policy(ABC):
    """Base class for all experiment-selection policies."""

    name: str = "policy"
    description: str = ""
    uses_cost: bool = False
    uses_information: bool = False

    @abstractmethod
    def select(self, context: SelectionContext) -> str:
        """Return the id of the experiment to run next.

        Must return an id from ``context.affordable()``. The runner checks this
        and raises ``PolicyError`` if the contract is broken.
        """

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return f"<{self.__class__.__name__} name={self.name!r}>"


def best_by_score(
    candidates: Sequence[str],
    scores: Sequence[float],
    costs: Sequence[float],
) -> str:
    """Pick the highest score; break ties by lower cost, then by input order.

    Deterministic tie-breaking matters: without it, two policies that are
    mathematically identical on a task could report different results because
    of set iteration order.
    """
    best_index = 0
    for index in range(1, len(candidates)):
        if scores[index] > scores[best_index] + 1e-12:
            best_index = index
        elif abs(scores[index] - scores[best_index]) <= 1e-12 and costs[index] < costs[best_index]:
            best_index = index
    return candidates[best_index]
