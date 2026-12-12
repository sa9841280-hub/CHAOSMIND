"""Information-guided selection: cost-blind and cost-aware.

The score of an experiment is either

    EIG(e)            (cost-blind)
    EIG(e) / c(e)     (cost-aware)

with EIG computed exactly from the finite hypothesis set:

    EIG(e) = H(h) - E_{p(o|e)}[ H(h | o, e) ]

The ratio form is simple and myopic. Prior work shows that under heterogeneous
costs it can be arbitrarily inferior to an optimal non-myopic policy (R30), so
this module does not assume the ratio is optimal. It is one defensible scoring
rule among several, and the benchmark reports where it fails.

A cost floor prevents division by a zero or near-zero cost.
"""

from __future__ import annotations

from chaosmind.inference.eig import (
    expected_information_gain,
    expected_information_gain_about_actions,
)
from chaosmind.policies.base import Policy, PolicyError, SelectionContext

COST_FLOOR = 1e-6
"""Smallest cost used as a divisor. Avoids a division by zero for free experiments."""


class InformationGainPolicyBase(Policy):
    """Shared scoring loop for the information-based policies."""

    cost_aware: bool = False
    decision_targeted: bool = False
    uses_information = True

    def score(self, context: SelectionContext, experiment_id: str) -> float:
        likelihood = context.likelihood_columns(experiment_id)
        if self.decision_targeted:
            gain = expected_information_gain_about_actions(
                context.posterior, likelihood, context.view.action_index()
            )
        else:
            gain = expected_information_gain(context.posterior, likelihood)
        if not self.cost_aware:
            return gain
        cost = max(context.view.experiment(experiment_id).cost, COST_FLOOR)
        return gain / cost

    def select(self, context: SelectionContext) -> str:
        options = context.affordable()
        if not options:
            raise PolicyError(f"{self.name}: no affordable experiment")
        scores = [self.score(context, experiment_id) for experiment_id in options]
        costs = [context.view.experiment(experiment_id).cost for experiment_id in options]
        # The cost-blind policy breaks ties by declared order only, so it stays
        # genuinely cost-blind. The cost-aware policy breaks ties by lower cost,
        # which is part of its scoring rule.
        best = 0
        for index in range(1, len(options)):
            if scores[index] > scores[best] + 1e-12:
                best = index
            elif (
                self.cost_aware
                and abs(scores[index] - scores[best]) <= 1e-12
                and costs[index] < costs[best]
            ):
                best = index
        return options[best]


class CostBlindInformationGainPolicy(InformationGainPolicyBase):
    name = "eig_cost_blind"
    description = "Expected information gain, cost ignored."
    cost_aware = False
    decision_targeted = False
    uses_cost = False


class CostAwareInformationGainPolicy(InformationGainPolicyBase):
    name = "eig_cost_aware"
    description = "Expected information gain per unit of measured experiment cost."
    cost_aware = True
    decision_targeted = False
    uses_cost = True


class DecisionTargetedInformationGainPolicy(InformationGainPolicyBase):
    """Exploratory seventh policy: information about the *fix*, per unit cost.

    It is not part of the pre-registered six. It exists to test the
    query-targeted objective suggested by R37 and R38. Results for it are
    reported in a separate table and are labelled exploratory.
    """

    name = "eig_decision_cost_aware"
    description = "Information about the action to take, per unit cost (exploratory)."
    cost_aware = True
    decision_targeted = True
    uses_cost = True
