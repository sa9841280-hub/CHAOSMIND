# Benchmark guide

## The problem the benchmark poses

A software failure has one true cause. You start with a finite list of competing explanations and
a finite set of executable experiments. Each experiment costs something, gives a noisy outcome,
and teaches you something about which explanation is right. You have a budget. Which experiment
should you run next?

That is the whole benchmark. It is deliberately small and fully controlled, so that a result can
be traced to the selector rather than to the mess of a real system.

## What a task contains

| Field | Meaning |
| --- | --- |
| `task_id` | Identifier, for example `dev-balanced-00` |
| `family` | Which parameter family generated it |
| `config` | The generator settings (counts, noise, difficulty, model error, …) |
| `prior` | The selector's starting belief over explanations |
| `costs` | One cost per experiment |
| `actions` | The fix attached to each explanation; some explanations share a fix |
| `truth_hypothesis` | The hidden cause |
| `truth_action` | The correct fix |
| `budgets` | The low, medium and high budget in cost units |

Explanation counts range from 4 to 12. Experiment counts range from 4 to 12. Outcome counts range
from 2 to 4.

## The 12 families

| Family | What it tests |
| --- | --- |
| `easy` | Baseline: 4 explanations, no noise |
| `balanced` | The default case: mild noise, mild cost spread |
| `many-hypotheses` | 12 explanations: a real triage list |
| `skewed-prior` | A decaying prior, misspecified half the time |
| `spiky-prior` | Most prior mass on one explanation, often the wrong one |
| `noisy` | 25% outcome noise |
| `very-noisy` | 35% noise, near the discrimination limit |
| `flat-cost` | All costs equal: cost-awareness should not help |
| `high-cost-spread` | Costs spread by an order of magnitude |
| `model-error` | The selector's likelihood model is wrong for 20% of entries |
| `hard` | 12 explanations, strong ambiguity, some model error |
| `many-experiments` | 12 experiments of mixed cost to choose from, no budget can run them all |

## Budgets

A budget is a fraction of the cost of running **every** experiment once:

- low = 15%
- medium = 35%
- high = 65%

A budget of 100% was rejected on purpose: every policy could then run the whole set and the
comparison would say nothing.

Budgets are matched: every policy on a task faces the same number.

## Under the hood of the generator

1. Each explanation gets a mixed-radix signature, so every pair differs on some experiment. The
   generator refuses to build an indistinguishable pair.
2. `difficulty` merges outcome classes, which makes single experiments weaker.
3. `noise` moves probability mass from the true outcome to the others.
4. `model_error` corrupts the *selector's* copy of the likelihood, never the environment's.
5. `fix_success` grows with cost, which gives the greedy-fix baseline a real signal.
6. Two permutations (which explanation gets which code, and which outcome label carries which
   code) make the likelihood table seed-dependent.

Every rule is in `src/chaosmind/benchmark/generator.py` and is covered by tests.

## Metrics

| Metric | Definition | Direction |
| --- | --- | --- |
| `bcct_mean` | Budget-censored cost to threshold: cost spent when the truth passed the threshold, else the full budget | lower |
| `accuracy` | MAP explanation equals the true explanation | higher |
| `solution_accuracy` | MAP action equals the true action | higher |
| `resolved_rate` | Share of runs that reached the threshold on the truth | higher |
| `n_experiments_mean` | Experiments executed | lower |
| `cost_spent_mean` | Sum of experiment costs | lower |
| `selection_ms_mean` | Wall-clock time inside `policy.select` | lower |
| `posterior_on_truth_mean` | Final probability on the true explanation | higher |

Why BCCT and not "experiments used": a policy that stops after one experiment with a wrong answer
would look excellent on experiments used. BCCT charges it the whole budget. The two metrics are
both reported so the trade-off is visible.

Why the unit of analysis is the task: the 30 replicates of one task are not 30 independent
observations of the world. They are averaged first, then the 24 task means are compared.

## Reading `summary.json`

| Key | Content |
| --- | --- |
| `meta` | Run id, wall clock, environment, spec, error count |
| `cells` | One entry per (split, budget level, policy) with every metric and its interval |
| `comparisons` | Paired comparisons against the three baselines, on BCCT and on experiments |
| `calibration` | Predicted information against realised entropy reduction, per policy |
| `by_family` | The same cells split by family, to show where a policy wins and loses |
| `tasks` | Full catalogue of the tasks, including the hidden truth |

`runs.csv` has one row per run and is the raw evidence. `manifest.json` records the command that
reproduces the run.

## Adding a family

Add an entry to `FAMILIES` in `src/chaosmind/benchmark/generator.py`. Then rebuild the benchmark.
Note that this changes task ids only if you change the list length or the master seed, so a new
family should be added *and* the held-out split re-generated with a recorded new seed. Changing
the task set after seeing results invalidates the pre-registration; record it in the amendments
table of the spec.

## Adding a policy

1. Subclass `Policy` from `chaosmind.policies.base`.
2. Implement `select(context)` and return an id from `context.affordable()`.
3. Register it in `POLICY_FACTORIES` in `src/chaosmind/policies/__init__.py`. Put it in
   `EXPLORATORY_POLICIES` unless it is part of the pre-registered set.
4. Add a test that it returns an affordable experiment and that its rule is what you think it is.

A policy that keeps state between steps will not reproduce, because the runner builds a fresh
instance for each episode. Put state in the context, not in the policy.
