"""Core data structures for the synthetic software-diagnosis benchmark.

Two objects are kept strictly apart:

``PolicyView``
    Everything a selection policy may see: the competing hypotheses, the
    available experiments, their costs, a prior and a likelihood model.
    It never contains the hidden explanation.

``GroundTruth``
    The hidden explanation and the generative model. Only the simulated
    environment and the evaluator hold this object.

``Task`` bundles both so that a single loader can build a task. The runner
passes only ``task.view`` to a policy, which makes the isolation explicit in
the type system rather than in a convention.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

PROB_TOLERANCE = 1e-9


class TaskDefinitionError(ValueError):
    """Raised when a generated or hand-written task is inconsistent."""


def _check_distribution(values: Tuple[float, ...], what: str) -> None:
    if not values:
        raise TaskDefinitionError(f"{what}: empty distribution")
    total = 0.0
    for value in values:
        if value != value or value < 0.0:  # NaN or negative
            raise TaskDefinitionError(f"{what}: invalid probability {value!r}")
        total += value
    if abs(total - 1.0) > PROB_TOLERANCE:
        raise TaskDefinitionError(f"{what}: probabilities sum to {total!r}, not 1.0")


@dataclass(frozen=True, slots=True)
class Hypothesis:
    """One competing explanation for the observed failure.

    ``action`` names the fix that is applied if this explanation is accepted.
    Several hypotheses may share one action, which is what makes a
    decision-targeted information objective meaningful: identifying the action
    is easier than identifying the hypothesis.
    """

    id: str
    label: str
    action: str


@dataclass(frozen=True, slots=True)
class Experiment:
    """One executable experiment with a measured cost.

    ``outcomes`` lists the possible observable results. ``fix_success`` holds,
    for each hypothesis index (in the order of ``PolicyView.hypotheses``), the
    probability that running this experiment and applying its associated
    action resolves the failure. It is the quantity the greedy-fix baseline
    maximises.
    """

    id: str
    label: str
    cost: float
    outcomes: Tuple[str, ...]
    fix_success: Tuple[float, ...]

    def __post_init__(self) -> None:
        if self.cost != self.cost or self.cost < 0.0:
            raise TaskDefinitionError(f"experiment {self.id}: invalid cost {self.cost!r}")
        if not self.outcomes:
            raise TaskDefinitionError(f"experiment {self.id}: no outcomes")
        for value in self.fix_success:
            if not 0.0 <= value <= 1.0:
                raise TaskDefinitionError(
                    f"experiment {self.id}: fix_success outside [0, 1]: {value!r}"
                )

    def success_for(self, hypothesis_index: int) -> float:
        return self.fix_success[hypothesis_index]


@dataclass(frozen=True, slots=True)
class LikelihoodModel:
    """P(outcome | hypothesis, experiment) as a dense three-index table.

    Index order is ``[hypothesis][experiment][outcome]``. Rows are validated at
    construction, so every later calculation can assume a proper distribution.
    """

    probs: Tuple[Tuple[Tuple[float, ...], ...], ...]

    def __post_init__(self) -> None:
        for h_index, by_experiment in enumerate(self.probs):
            for e_index, row in enumerate(by_experiment):
                _check_distribution(row, f"likelihood[h={h_index}, e={e_index}]")

    def p(self, h_index: int, e_index: int, o_index: int) -> float:
        return self.probs[h_index][e_index][o_index]

    def row(self, h_index: int, e_index: int) -> Tuple[float, ...]:
        return self.probs[h_index][e_index]

    def n_hypotheses(self) -> int:
        return len(self.probs)

    def n_experiments(self) -> int:
        return len(self.probs[0]) if self.probs else 0


@dataclass(frozen=True, slots=True)
class PolicyView:
    """The complete information available to a selection policy."""

    task_id: str
    hypotheses: Tuple[Hypothesis, ...]
    experiments: Tuple[Experiment, ...]
    likelihood: LikelihoodModel
    prior: Tuple[float, ...]

    def __post_init__(self) -> None:
        if len(self.hypotheses) < 2:
            raise TaskDefinitionError(f"{self.task_id}: needs at least two hypotheses")
        if not self.experiments:
            raise TaskDefinitionError(f"{self.task_id}: needs at least one experiment")
        if len(self.prior) != len(self.hypotheses):
            raise TaskDefinitionError(f"{self.task_id}: prior length mismatch")
        _check_distribution(self.prior, f"{self.task_id} prior")
        if self.likelihood.n_hypotheses() != len(self.hypotheses):
            raise TaskDefinitionError(f"{self.task_id}: likelihood rows mismatch")
        if self.likelihood.n_experiments() != len(self.experiments):
            raise TaskDefinitionError(f"{self.task_id}: likelihood columns mismatch")
        for e_index, experiment in enumerate(self.experiments):
            if len(experiment.fix_success) != len(self.hypotheses):
                raise TaskDefinitionError(
                    f"{self.task_id}: fix_success length mismatch for {experiment.id}"
                )
            for h_index in range(len(self.hypotheses)):
                if len(self.likelihood.row(h_index, e_index)) != len(experiment.outcomes):
                    raise TaskDefinitionError(
                        f"{self.task_id}: outcome count mismatch for {experiment.id}"
                    )
        self.index_experiments()
        self.index_hypotheses()

    def index_experiments(self) -> dict[str, int]:
        return {experiment.id: i for i, experiment in enumerate(self.experiments)}

    def index_hypotheses(self) -> dict[str, int]:
        return {hypothesis.id: i for i, hypothesis in enumerate(self.hypotheses)}

    def experiment(self, experiment_id: str) -> Experiment:
        for candidate in self.experiments:
            if candidate.id == experiment_id:
                return candidate
        raise KeyError(experiment_id)

    def action_index(self) -> Tuple[int, ...]:
        """Map each hypothesis to a dense action index."""
        order: dict[str, int] = {}
        mapping = []
        for hypothesis in self.hypotheses:
            if hypothesis.action not in order:
                order[hypothesis.action] = len(order)
            mapping.append(order[hypothesis.action])
        return tuple(mapping)

    def n_actions(self) -> int:
        return max(self.action_index()) + 1


@dataclass(frozen=True, slots=True)
class GroundTruth:
    """The hidden explanation. Never given to a policy."""

    hypothesis_id: str
    hypothesis_index: int
    action: str
    likelihood: LikelihoodModel


@dataclass(frozen=True, slots=True)
class TaskConfig:
    """The knobs of the generator. Changing one creates a different task family."""

    n_hypotheses: int
    n_experiments: int
    prior_kind: str
    cost_heterogeneity: float
    noise: float
    difficulty: float
    model_error: float
    prior_misspecification: float
    uninformative: int = 0

    def as_dict(self) -> dict[str, object]:
        return {
            "n_hypotheses": self.n_hypotheses,
            "n_experiments": self.n_experiments,
            "prior_kind": self.prior_kind,
            "cost_heterogeneity": self.cost_heterogeneity,
            "noise": self.noise,
            "difficulty": self.difficulty,
            "model_error": self.model_error,
            "prior_misspecification": self.prior_misspecification,
            "uninformative": self.uninformative,
        }


@dataclass(frozen=True, slots=True)
class Task:
    """A policy view plus its hidden ground truth."""

    task_id: str
    split: str
    family: str
    seed: int
    config: TaskConfig
    view: PolicyView
    truth: GroundTruth

    def check_isolation(self) -> None:
        """Fail loudly if the view can reach the hidden explanation."""
        allowed = {
            "task_id",
            "hypotheses",
            "experiments",
            "likelihood",
            "prior",
        }
        for attribute in ("truth", "ground_truth", "answer", "solution"):
            if hasattr(self.view, attribute):
                raise TaskDefinitionError(
                    f"{self.task_id}: policy view exposes attribute {attribute!r}"
                )
        unknown = set(dir(self.view)) - allowed
        # dir() returns methods too; only fields matter.
        field_names = set(getattr(self.view, "__dataclass_fields__", {}).keys())
        if field_names != allowed:
            raise TaskDefinitionError(
                f"{self.task_id}: policy view fields {sorted(field_names)} differ from "
                f"{sorted(allowed)} (unknown: {sorted(unknown)})"
            )
