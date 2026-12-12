"""Selection policies.

The six pre-registered policies are ``random``, ``scripted``, ``greedy_fix``,
``eig_cost_blind``, ``eig_cost_aware`` and ``falsification``. One exploratory
policy, ``eig_decision_cost_aware``, is registered separately and never pooled
with the six.
"""

from __future__ import annotations

from typing import Callable

from chaosmind.policies.base import Observation, Policy, PolicyError, SelectionContext
from chaosmind.policies.baselines import (
    GreedyFixPolicy,
    RandomPolicy,
    ScriptedPolicy,
    ScriptedShuffledPolicy,
)
from chaosmind.policies.falsification import LogicalFalsificationPolicy
from chaosmind.policies.information_gain import (
    CostAwareInformationGainPolicy,
    CostBlindInformationGainPolicy,
    DecisionTargetedInformationGainPolicy,
)

__all__ = [
    "Observation",
    "Policy",
    "PolicyError",
    "SelectionContext",
    "RandomPolicy",
    "ScriptedPolicy",
    "ScriptedShuffledPolicy",
    "GreedyFixPolicy",
    "CostBlindInformationGainPolicy",
    "CostAwareInformationGainPolicy",
    "LogicalFalsificationPolicy",
    "DecisionTargetedInformationGainPolicy",
    "POLICY_FACTORIES",
    "PREREGISTERED_POLICIES",
    "EXPLORATORY_POLICIES",
    "FOLLOW_UP_POLICIES",
    "build_policy",
    "available_policies",
]

POLICY_FACTORIES: dict[str, Callable[[], Policy]] = {
    RandomPolicy.name: RandomPolicy,
    ScriptedPolicy.name: ScriptedPolicy,
    ScriptedShuffledPolicy.name: ScriptedShuffledPolicy,
    GreedyFixPolicy.name: GreedyFixPolicy,
    CostBlindInformationGainPolicy.name: CostBlindInformationGainPolicy,
    CostAwareInformationGainPolicy.name: CostAwareInformationGainPolicy,
    LogicalFalsificationPolicy.name: LogicalFalsificationPolicy,
    DecisionTargetedInformationGainPolicy.name: DecisionTargetedInformationGainPolicy,
}

PREREGISTERED_POLICIES: tuple[str, ...] = (
    "random",
    "scripted",
    "greedy_fix",
    "eig_cost_blind",
    "eig_cost_aware",
    "falsification",
)

EXPLORATORY_POLICIES: tuple[str, ...] = ("eig_decision_cost_aware",)

FOLLOW_UP_POLICIES: tuple[str, ...] = ("scripted_shuffled",)
"""Policies added after the pre-registration, for the Phase 1.1 investigation.

They are never part of the original six and never enter the Phase 1 confirmatory
comparison. The original run's default policy set is unchanged.
"""


def available_policies(include_exploratory: bool = True) -> tuple[str, ...]:
    names = (
        PREREGISTERED_POLICIES
        + (EXPLORATORY_POLICIES if include_exploratory else ())
        + FOLLOW_UP_POLICIES
    )
    return tuple(names)


def build_policy(name: str) -> Policy:
    try:
        factory = POLICY_FACTORIES[name]
    except KeyError:
        known = ", ".join(sorted(POLICY_FACTORIES))
        raise ValueError(f"unknown policy {name!r}; known policies: {known}") from None
    return factory()
