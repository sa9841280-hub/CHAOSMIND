"""The three non-information baselines: random, scripted order and greedy-fix."""

from __future__ import annotations

import random

from chaosmind.policies.base import Policy, PolicyError, SelectionContext


class RandomPolicy(Policy):
    """Pick uniformly at random among the affordable remaining experiments.

    This is the honest floor. Prior work shows it is hard to beat, especially
    at small budgets (R42, R43, R44 in research/prior_art/REFERENCES.md).
    """

    name = "random"
    description = "Uniform random choice among affordable experiments."
    uses_cost = False
    uses_information = False

    def select(self, context: SelectionContext) -> str:
        options = context.affordable()
        if not options:
            raise PolicyError("random: no affordable experiment")
        return context.rng.choice(options)


class ScriptedPolicy(Policy):
    """Follow the declared experiment order, as a runbook or checklist would.

    Non-adaptive: the order does not depend on what has been observed. The
    generator does not arrange the order adversarially, so this baseline is
    neither helped nor sabotaged by construction.
    """

    name = "scripted"
    description = "Declared experiment order, first affordable entry first."
    uses_cost = False
    uses_information = False

    def select(self, context: SelectionContext) -> str:
        options = set(context.affordable())
        if not options:
            raise PolicyError("scripted: no affordable experiment")
        for experiment in context.view.experiments:
            if experiment.id in options:
                return experiment.id
        raise PolicyError("scripted: no affordable experiment in the declared order")


class GreedyFixPolicy(Policy):
    """Maximise the immediate probability that the experiment resolves the failure.

    Score(e) = sum_h p(h) * P(fix works | h, e). This ignores what the
    experiment would teach us, which is exactly the contrast H1' is about.
    The action model is supplied by the task, not learned.
    """

    name = "greedy_fix"
    description = "Highest immediate probability of an actionable fix."
    uses_cost = False
    uses_information = False

    def select(self, context: SelectionContext) -> str:
        options = context.affordable()
        if not options:
            raise PolicyError("greedy_fix: no affordable experiment")
        scores = []
        costs = []
        for experiment_id in options:
            experiment = context.view.experiment(experiment_id)
            score = 0.0
            for h_index, probability in enumerate(context.posterior):
                if probability == 0.0:
                    continue
                # fix_success is aligned with the order of view.hypotheses.
                score += probability * experiment.success_for(h_index)
            scores.append(score)
            costs.append(experiment.cost)
        best = max(range(len(options)), key=lambda i: (scores[i], -costs[i], -i))
        return options[best]
