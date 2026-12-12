# Phase 1 Results

**Run:** `confirmatory-2026-12-11`
**Command:** `python -m chaosmind run --splits dev,eval --replicates 30`
**Data:** `experiments/phase1/confirmatory-2026-12-11/` (`runs.csv`, `summary.json`, `report.md`)
**Environment:** CPython 3.12.10, Windows 11, no GPU, no network
**Size:** 48 tasks, 30 replicates, 3 budgets, 7 policies → 30,240 runs, **0 errors**, 14.0 s wall clock
**Design:** pre-registered in [PHASE_1_BENCHMARK_SPEC.md](PHASE_1_BENCHMARK_SPEC.md) before this run
**Unit of analysis:** the task (24 held-out tasks), replicates averaged within a task

Evidence labels: **[M]** measured in this run · **[A]** my analysis · **[L]** limitation.

---

## 1. Verdict

**H1′ is partially supported.** Two of its three clauses hold on the held-out split. The clause
about scripted order does not.

| Clause | Registered test | Result | Verdict |
| --- | --- | --- | --- |
| Beats **random** at medium budget | `eig_cost_aware` vs `random`, BCCT, eval, medium | +0.235, 95% CI [+0.054, +0.482] | **supported** |
| Beats **greedy-fix** at medium budget | same, vs `greedy_fix` | +0.262, 95% CI [+0.041, +0.583] | **supported** |
| Beats **scripted order** at medium budget | same, vs `scripted` | +0.016, 95% CI [−0.002, +0.048] | **not supported** (interval contains zero) |
| No advantage at very small budget | same, vs `random`, low | +0.033, 95% CI [−0.000, +0.099] | **supported** |

So the selector is better than a random search and better than a "fix first" heuristic. It is
**not** better than a fixed checklist. That is the main result, and it is not flattering.

## 2. Primary test

`eig_cost_aware` versus `random`, medium budget, held-out split, on BCCT (budget-censored cost to
threshold; lower is better):

| | `eig_cost_aware` | `random` |
| --- | --- | --- |
| BCCT | 2.113 [1.872, 2.379] | 2.348 [2.116, 2.609] |
| Diagnosis accuracy | 0.617 | 0.393 |
| Solution accuracy | 0.642 | 0.440 |
| Resolved rate | 0.260 | 0.053 |
| Experiments used | 1.94 | 2.27 |

The paired advantage is **+0.235 cost units** with a 95% interval of **[+0.054, +0.482]**, which
excludes zero, and the selector spent less on 29% of tasks (ties on the rest). The direction of the
effect is the same on the dev split (+0.184 [+0.029, +0.397]), which was used only for the pilot.

The accuracy difference is much larger than the cost difference (0.617 against 0.393). That is
because BCCT charges an unresolved run only the full budget: both policies often stop with a
diffuse posterior, and the cost metric cannot see how wrong they were. **[A]** Accuracy is the
clearer signal here; BCCT is the registered one.

## 3. All policies, held-out split

Lower BCCT and fewer experiments are better. Intervals are 95% bootstrap over tasks.

### Medium budget (35% of the full cost)

| Policy | BCCT [95% CI] | Accuracy | Resolved | Experiments |
| --- | --- | --- | --- | --- |
| `eig_cost_aware` | **2.113** [1.872, 2.379] | **0.617** | **0.260** | 1.94 |
| `scripted` | 2.129 [1.904, 2.387] | 0.572 | 0.254 | 1.86 |
| `falsification` | 2.173 [1.944, 2.435] | 0.560 | 0.182 | 1.96 |
| `eig_cost_blind` | 2.168 [1.941, 2.427] | 0.588 | 0.218 | 1.88 |
| `eig_decision_cost_aware` (exploratory) | 2.156 [1.906, 2.427] | 0.581 | 0.182 | 1.96 |
| `random` | 2.348 [2.116, 2.609] | 0.393 | 0.053 | 2.27 |
| `greedy_fix` | 2.375 [2.112, 2.683] | 0.249 | 0.042 | 1.66 |

### High budget (65%)

| Policy | BCCT [95% CI] | Accuracy | Resolved | Experiments |
| --- | --- | --- | --- | --- |
| `eig_cost_aware` | **3.129** [2.623, 3.694] | 0.715 | 0.560 | 2.48 |
| `scripted` | 3.168 [2.685, 3.722] | 0.744 | 0.550 | 2.48 |
| `eig_cost_blind` | 3.233 [2.744, 3.791] | 0.732 | 0.514 | 2.48 |
| `falsification` | 3.326 [2.846, 3.873] | 0.724 | 0.490 | 2.65 |
| `random` | 4.185 [3.747, 4.671] | 0.531 | 0.239 | 3.76 |
| `greedy_fix` | 4.335 [3.782, 4.929] | 0.407 | 0.160 | 3.00 |

### Low budget (15%)

| Policy | BCCT [95% CI] | Accuracy | Resolved |
| --- | --- | --- | --- |
| `scripted` | 0.979 [0.889, 1.087] | 0.361 | 0.040 |
| `falsification` | 0.980 [0.893, 1.087] | 0.350 | 0.039 |
| `eig_cost_blind` | 0.982 [0.895, 1.087] | 0.351 | 0.037 |
| `eig_cost_aware` | 0.984 [0.896, 1.087] | 0.307 | 0.036 |
| `random` | 1.017 [0.913, 1.134] | 0.314 | 0.011 |

At this budget a policy can afford about one experiment, and the differences are inside the
intervals. **[M]** The selector does not "win" here, which is what H1′ declared in advance.

## 4. Paired comparisons, held-out split, BCCT

Positive means the policy spent less than the baseline. Only intervals that exclude zero count.

| Budget | Policy | vs | Advantage | 95% CI | Task win rate |
| --- | --- | --- | --- | --- | --- |
| medium | `eig_cost_aware` | random | +0.235 | [+0.054, +0.482] | 0.29 |
| medium | `eig_cost_aware` | greedy_fix | +0.262 | [+0.041, +0.583] | 0.29 |
| medium | `eig_cost_aware` | scripted | +0.016 | [−0.002, +0.048] | 0.17 |
| medium | `falsification` | random | +0.174 | [+0.020, +0.390] | 0.21 |
| medium | `falsification` | scripted | −0.044 | [−0.118, +0.003] | 0.08 |
| medium | `eig_cost_blind` | scripted | −0.038 | [−0.111, +0.006] | 0.12 |
| high | `eig_cost_aware` | random | +1.056 | [+0.586, +1.613] | 0.58 |
| high | `eig_cost_aware` | scripted | +0.039 | [−0.010, +0.095] | 0.29 |
| high | `falsification` | scripted | −0.158 | [−0.366, +0.015] | 0.21 |
| low | `eig_cost_aware` | random | +0.033 | [−0.000, +0.099] | 0.04 |

36 secondary comparisons were computed (4 informative policies × 3 baselines × 3 budgets) plus 12
on the experiment count. They are not corrected for multiplicity and are reported as estimates,
not as confirmed effects. The single pre-registered test is the first row.

## 5. Where the selector loses

**[M]** Results by family on the held-out split, medium budget:

| Family | Selector accuracy | Random accuracy | Selector BCCT | Random BCCT |
| --- | --- | --- | --- | --- |
| balanced | 0.744 | 0.589 | 1.383 | 2.093 |
| many-hypotheses | 0.756 | 0.233 | 1.776 | 2.921 |
| high-cost-spread | 0.533 | 0.383 | 2.380 | 3.004 |
| flat-cost | 0.306 | 0.194 | 2.394 | 3.009 |
| model-error | 0.572 | 0.444 | 1.917 | 2.226 |
| skewed-prior | 0.772 | 0.389 | 1.826 | 2.199 |
| many-experiments | 0.467 | 0.594 | 2.692 | 4.150 |
| noisy | 0.200 | 0.061 | 2.300 | 2.300 |
| very-noisy | 0.400 | 0.433 | 2.300 | 2.300 |
| hard | 0.306 | 0.128 | 2.300 | 2.300 |
| spiky-prior | 0.500 | 0.500 | 2.300 | 2.300 |

Four families are ties at the budget cap: `noisy`, `very-noisy`, `hard` and `spiky-prior` never
reach the threshold, so BCCT equals the budget for every policy. In those families the metric is
blind, and accuracy is the only signal — where `random` beats the selector in `very-noisy`
(0.433 against 0.400) and `scripted` beats it in `noisy` (0.322 against 0.200).

`many-experiments`: `random` has higher final accuracy (0.594 against 0.467) but a much worse BCCT
(4.150 against 2.692). **[A]** Reading: with 12 alternatives, one early lucky draw can leave random
with a high MAP without ever crossing the threshold, while the selector spends a little more to
actually resolve. This is a case where the metric and the plain accuracy disagree, and it should
not be smoothed away.

## 6. Information calibration

Predicted EIG of the chosen experiment against the observed drop in posterior entropy, all steps:

| Policy | Predicted | Realised | MAE | Pearson r |
| --- | --- | --- | --- | --- |
| `eig_cost_blind` | 0.456 | 0.440 | 0.062 | 0.891 |
| `scripted` | 0.451 | 0.445 | 0.055 | 0.917 |
| `falsification` | 0.426 | 0.413 | 0.066 | 0.903 |
| `eig_cost_aware` | 0.422 | 0.403 | 0.070 | 0.876 |
| `random` | 0.204 | 0.193 | 0.042 | 0.915 |

**[M]** The estimator is well calibrated: predicted information is on average 0.02 nats higher than
realised, with a mean absolute error of 0.07 nats. The prediction is not systematically inflated,
so the selector is not being fooled by its own estimator on this benchmark. This is the cheapest of
the six assumptions in the charter to check, and it passes.

## 7. Cost of the method

| Item | Value |
| --- | --- |
| Wall clock, whole benchmark | 14.0 s (30,240 episodes) |
| Selection time per episode, `eig_cost_aware` | 0.31 ms at high budget, 0.25 ms at medium, 0.11 ms at low |
| Selection time per episode, `random` | 0.017 ms |
| Memory | No measurable pressure; all state is per-episode |

**[M]** The selector costs about 18 times more thinking time than random. In this benchmark the
experiments are free simulations, so the overhead is irrelevant. In a real system one experiment
costs minutes to hours, and the ratio would still favour selection. **[A]** The number that matters
for the general claim is the one this benchmark cannot give: selection time against real
experiment time.

## 8. Clause-by-clause reading of H1′

| Part of H1′ | Status |
| --- | --- |
| "ranks experiments by expected information about the decision per unit of measured cost" | Implemented as registered. Decision-targeted variant was exploratory and did **not** outperform the hypothesis-targeted one (BCCT 2.156 vs 2.113, intervals overlap). |
| "reaches a verified solution in fewer experiments than random" | **Supported.** Fewer experiments (+0.322 [+0.053, +0.657] at medium) and lower BCCT. |
| "…than scripted-order" | **Not supported.** |
| "…and greedy-fix selection" | **Supported** on cost and accuracy, but greedy-fix used fewer experiments (1.66 against 1.94) because it prefers cheap-looking wins and stops early. |
| "does not beat random at very small budgets" | **Supported.** |

## 9. Threats to validity

1. **[L] One generator, one author.** The held-out split comes from the same generator as the dev
   split. It protects against tuning on specific tasks, not against the design favouring one
   policy.
2. **[L] The selector has the right model.** On 11 of 12 families the likelihood given to the
   selector is the one that generated the data. Only `model-error` corrupts it. This favours the
   information-based policies by construction.
3. **[L] Small sample.** 24 held-out tasks. The intervals are honest but wide, and a real effect
   under about 0.2 cost units would read as inconclusive.
4. **[L] The falsification baseline is simplified.** It is not LDFI. A win over it says little
   about LDFI, and here there is no win anyway.
5. **[L] The scripted baseline may be lucky in construction.** The declared order happens to be
   the order in which the signature code was built, so early experiments are not systematically
   worse. That was not deliberate, but it is a plausible explanation for why scripted is strong,
   and it should be checked by shuffling the declared order as a follow-up.
6. **[L] BCCT is blind in four families** where nothing reaches the threshold. The metric is
   reported with the resolved rate beside it for that reason.
7. **[L] Nothing here is about real software.** The tasks are categorical draws. The claim is
   about the selection mechanism, not about debugging a real repository.

## 10. What this run does not show

- It does not show that information-guided selection beats a checklist. It does not.
- It does not show that the ratio rule is better than a budgeted (knapsack) form. Only the ratio
  was tested.
- It does not show that the effect survives a wrong likelihood model outside the `model-error`
  family, or a cost model with error. Costs are exact here.
- It does not show anything about real CI runs, real failure modes or real wall-clock cost.
- It does not confirm the active-learning cold-start finding [R42][R43][R44]. It is consistent
  with it at the low budget, but one budget level is not a boundary curve (gap G5 remains open).

## 11. Reproduce

```bash
export PYTHONPATH=src                # Windows cmd: set PYTHONPATH=src
python -m chaosmind run --splits dev,eval --replicates 30 --out experiments/phase1 --run-id confirmatory-2026-12-11
python -m chaosmind report --results experiments/phase1/confirmatory-2026-12-11
```

The run is deterministic: the same command reproduces the same `runs.csv`.

## 12. Next milestone

**Shuffle the declared experiment order and re-run the scripted baseline** (cheap, one afternoon,
and it tests threat 5). If scripted is still equal to the selector, the honest conclusion is that
this benchmark does not separate them and the next step is a task class where the order is
genuinely arbitrary — for example, a real flaky-test corpus.
