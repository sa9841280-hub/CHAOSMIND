"""The non-information baselines: random, scripted order, shuffled order, greedy-fix."""

from __future__ import annotations

import random

from chaosmind.policies.base import Policy, PolicyError, SelectionContext
from chaosmind.reproducibility.seeding import derive_seed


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

    Non-adaptive: the order does not depend on what has been observed.

    Construction is not neutral. The generator does not arrange the order
    adversarially, but it does make early experiments more informative: it
    widens outcome capacity starting at experiment 0, and low-order hypothesis
    bits separate hypotheses first. A policy that starts at experiment 0
    therefore gains an advantage that is not due to selection quality. The
    Phase 1.1 follow-up measured this: on the held-out split at the medium
    budget the declared order beat a random permutation of itself by +0.213
    BCCT (95% CI [+0.049, +0.438]). See research/PHASE_1_1_RESULTS.md. This
    baseline is kept as it was, because the Phase 1 result is pre-registered;
    ``ScriptedShuffledPolicy`` is the fairer comparison.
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


class ScriptedShuffledPolicy(Policy):
    """Follow a permuted declared order, fixed for the whole episode.

    This is the fairer scripted baseline requested for the Phase 1.1 follow-up.
    The original ``scripted`` policy walks the generator's experiment order,
    which may correlate with how the generator makes early experiments more
    discriminating. This policy keeps the same non-adaptive behaviour but draws
    a random permutation first, so any advantage of a particular position is
    spread out over the run.

    The permutation is a pure function of the episode seed and the task id, so
    the policy stays stateless: it recomputes the same order on every call, and
    no state leaks between tasks. It never looks at the hidden explanation.
    """

    name = "scripted_shuffled"
    description = "A reproducible random permutation of the declared order, followed non-adaptively."
    uses_cost = False
    uses_information = False
    records_order = True
    """Tells the runner to write the generated order into the episode trace."""

    SALT = "scripted-shuffled-order"

    def planned_order(self, view, seed: int) -> tuple[str, ...]:
        """The permutation used for this episode. Deterministic in (seed, task)."""
        order = [experiment.id for experiment in view.experiments]
        rng = random.Random(derive_seed(seed, self.SALT, view.task_id))
        rng.shuffle(order)
        return tuple(order)

    def select(self, context: SelectionContext) -> str:
        options = set(context.affordable())
        if not options:
            raise PolicyError("scripted_shuffled: no affordable experiment")
        for experiment_id in self.planned_order(context.view, context.seed):
            if experiment_id in options:
                return experiment_id
        raise PolicyError("scripted_shuffled: no affordable experiment in the shuffled order")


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
