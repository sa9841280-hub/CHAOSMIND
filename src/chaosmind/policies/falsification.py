"""Logical-falsification baseline.

The policy keeps a set of explanations that are still *consistent* with every
observation. An explanation is removed when its modelled likelihood for an
observed outcome falls below ``CONSISTENCY_THRESHOLD``. Among the remaining
explanations it picks the experiment whose outcome distribution is least
predictable under a uniform belief over that set, which is the experiment that
splits the survivors most evenly.

Differences from LDFI (R46), stated so the comparison is not overstated:

* LDFI derives a logical formula from the lineage of a successful execution and
  asks a SAT solver for fault sets that would falsify it, with a completeness
  guarantee relative to its fault model. This policy has no lineage, no
  formula and no solver. It eliminates from a fixed, enumerable explanation set.
* LDFI does not model outcome noise. Here, noise above the consistency
  threshold makes elimination impossible, which is a real and measured
  weakness of the falsification rule, not a bug.
* LDFI is cost-blind by design. This policy is cost-blind in its score and uses
  cost only to break ties, which is the fairest reading of the baseline.
"""

from __future__ import annotations

import math

from chaosmind.hypotheses.posterior import entropy
from chaosmind.policies.base import Policy, PolicyError, SelectionContext

CONSISTENCY_THRESHOLD = 0.5
"""An explanation is eliminated when P(observed outcome | h, e) is below this.

0.5 means "the observation is more likely under a different explanation". A
lower threshold makes falsification more tolerant of noise; a higher threshold
makes it eliminate faster but makes it fragile. The choice is a modelling
decision, documented in docs/ALGORITHM_DESIGN.md.
"""


def consistent_set(context: SelectionContext, threshold: float = CONSISTENCY_THRESHOLD) -> tuple[int, ...]:
    """Hypothesis indices that no observation has ruled out."""
    eliminated: set[int] = set()
    for observation in context.history:
        e_index = context.experiment_index(observation.experiment_id)
        o_index = observation.outcome_index
        for h_index in range(len(context.view.hypotheses)):
            if context.view.likelihood.p(h_index, e_index, o_index) < threshold:
                eliminated.add(h_index)
    survivors = tuple(
        h_index for h_index in range(len(context.view.hypotheses)) if h_index not in eliminated
    )
    return survivors


class LogicalFalsificationPolicy(Policy):
    name = "falsification"
    description = "Eliminate explanations inconsistent with observations; split the rest."
    uses_cost = False
    uses_information = True

    def __init__(self, threshold: float = CONSISTENCY_THRESHOLD) -> None:
        if not 0.0 < threshold <= 1.0:
            raise ValueError("threshold must lie in (0, 1]")
        self.threshold = threshold

    def select(self, context: SelectionContext) -> str:
        options = context.affordable()
        if not options:
            raise PolicyError("falsification: no affordable experiment")

        survivors = consistent_set(context, self.threshold)
        if not survivors:
            # The model and the observations contradict each other. Falling back
            # to the full set is honest: the policy has no logical grounds to
            # eliminate anything. The event is recorded in the run trace.
            survivors = tuple(range(len(context.view.hypotheses)))

        weight = 1.0 / len(survivors)
        scores = []
        costs = []
        for experiment_id in options:
            e_index = context.experiment_index(experiment_id)
            n_outcomes = len(context.view.experiment(experiment_id).outcomes)
            marginals = [0.0] * n_outcomes
            for h_index in survivors:
                row = context.view.likelihood.row(h_index, e_index)
                for o_index in range(n_outcomes):
                    marginals[o_index] += weight * row[o_index]
            total = math.fsum(marginals)
            normalised = [value / total for value in marginals] if total > 0.0 else marginals
            scores.append(entropy(normalised))
            costs.append(context.view.experiment(experiment_id).cost)

        best = 0
        for index in range(1, len(options)):
            if scores[index] > scores[best] + 1e-12:
                best = index
            elif abs(scores[index] - scores[best]) <= 1e-12 and costs[index] < costs[best]:
                best = index
        return options[best]
