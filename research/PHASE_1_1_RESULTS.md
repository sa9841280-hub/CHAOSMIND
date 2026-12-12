# Phase 1.1 — Scripted Order Bias: Results

**Run:** `experiments/phase1_1/followup-2026-12-12/`
**Date:** 2026-12-12
**Status:** **exploratory follow-up.** This is not a confirmatory result and it does not replace
[PHASE_1_RESULTS.md](PHASE_1_RESULTS.md).
**Design:** fixed before the run in [PHASE_1_1_ORDER_BIAS_SPEC.md](PHASE_1_1_ORDER_BIAS_SPEC.md).

---

## 1. Question

In Phase 1, the cost-aware information-gain selector did **not** beat the `scripted` baseline
(fixed declared experiment order) on the held-out split at the medium budget:

- `eig_cost_aware` vs `scripted`: +0.016 BCCT, 95% CI [−0.002, +0.048] — inconclusive.

This follow-up asks whether that parity comes from a real property of fixed orders, or from the
benchmark generator making early experiments (the ones `scripted` runs first) unusually
informative.

## 2. What was run

- 48 existing tasks (24 dev, 24 eval), 12 families, unchanged.
- Budgets unchanged: low 15%, medium 35%, high 65% of total task cost. `delta = 0.8`.
- 30 replicates per (task, policy, budget).
- Four policies: `scripted`, new `scripted_shuffled`, `eig_cost_aware`, `random`.
- **17,280 runs, 0 errors**, 4.2 s wall clock.
- Statistics: paired percentile bootstrap over tasks, 10,000 resamples, 95%. Positive difference
  means the first policy spent less (lower BCCT is better).

`scripted_shuffled` draws one random permutation of the declared order per episode from
`SHA-256(episode seed, salt, task id)`, follows it non-adaptively, skips entries that do not fit
the remaining budget, and writes the order into the trace (`declared_order` in `runs.csv`).

## 3. Main result: order bias is detected

Eval split, medium budget, paired BCCT difference:

| Comparison | Mean BCCT advantage | 95% CI | Task wins |
| --- | --- | --- | --- |
| `scripted` vs `scripted_shuffled` | **+0.213** | **[+0.049, +0.438]** | 7/24 |
| `eig_cost_aware` vs `scripted_shuffled` | **+0.230** | **[+0.050, +0.484]** | 7/24 |
| `eig_cost_aware` vs `scripted` | +0.016 | [−0.002, +0.048] | 4/24 |
| `scripted_shuffled` vs `random` | +0.005 | [−0.006, +0.016] | 6/24 |

Reading, per the rules fixed in the design note:

1. The declared order beats a random permutation of itself, and the interval excludes zero.
   **The Phase 1 `scripted` baseline was helped by its order.**
2. The cost-aware selector beats the shuffled baseline with a similar margin, and that interval
   also excludes zero. **The Phase 1 conclusion survives a fairer scripted baseline.**
3. The cost-aware selector still does not beat the original `scripted` order, and that interval
   still contains zero. The Phase 1 "does not beat a fixed order" statement is unchanged.
4. A random fixed permutation performs like `random` selection. In this benchmark, the value of
   the declared order is not "being fixed"; it is **starting at experiment 0**.

All three budgets, eval split:

| Budget | `scripted` − `scripted_shuffled` | `eig_cost_aware` − `scripted_shuffled` |
| --- | --- | --- |
| low | +0.042 [0.000, +0.125] (inconclusive) | +0.037 [0.000, +0.111] (inconclusive) |
| medium | +0.213 [+0.049, +0.438] | +0.230 [+0.050, +0.484] |
| high | +1.047 [+0.584, +1.580] | +1.086 [+0.598, +1.663] |

The dev split gives the same pattern (medium +0.185 [+0.034, +0.385]; high +1.004
[+0.571, +1.493]). No budget shows a sign flip.

## 4. Per-policy results, eval split

| Budget | Policy | BCCT | 95% CI | Diagnosis acc. | Resolved | Experiments |
| --- | --- | --- | --- | --- | --- | --- |
| low | `scripted` | 0.979 | [0.889, 1.087] | 0.361 | 0.040 | 1.01 |
| low | `scripted_shuffled` | 1.021 | [0.913, 1.141] | 0.310 | 0.007 | 1.07 |
| low | `eig_cost_aware` | 0.984 | [0.896, 1.087] | 0.307 | 0.036 | 1.02 |
| low | `random` | 1.017 | [0.913, 1.134] | 0.314 | 0.011 | 1.05 |
| medium | `scripted` | 2.129 | [1.904, 2.387] | 0.572 | 0.254 | 1.86 |
| medium | `scripted_shuffled` | 2.343 | [2.108, 2.607] | 0.415 | 0.074 | 2.28 |
| medium | `eig_cost_aware` | 2.113 | [1.872, 2.379] | 0.617 | 0.260 | 1.94 |
| medium | `random` | 2.348 | [2.116, 2.609] | 0.393 | 0.053 | 2.27 |
| high | `scripted` | 3.168 | [2.685, 3.722] | 0.744 | 0.550 | 2.48 |
| high | `scripted_shuffled` | 4.215 | [3.770, 4.708] | 0.500 | 0.201 | 3.78 |
| high | `eig_cost_aware` | 3.129 | [2.623, 3.694] | 0.715 | 0.560 | 2.48 |
| high | `random` | 4.185 | [3.747, 4.671] | 0.531 | 0.239 | 3.76 |

Solution accuracy follows diagnosis accuracy closely and is in `analysis.json`.

Selection overhead per episode (mean, eval split): `eig_cost_aware` 0.09 / 0.22 / 0.27 ms at
low / medium / high budget, `scripted_shuffled` 0.02 / 0.05 / 0.07 ms, `scripted` and `random`
below 0.02 ms at every budget. The shuffled policy costs a
little more than `scripted` because it derives the permutation on every call. It stays far
below the information policies.

The Phase 1 primary comparison reproduces here: eval, medium, `eig_cost_aware` − `random` =
2.348 − 2.113 = **+0.235** BCCT, the same value reported in Phase 1.

## 5. Why: the generator is position-biased

Measured on all 48 tasks (prior EIG of each experiment under the policy's own model):

| Position | Tasks | Mean prior EIG (nats) | Mean outcomes | Mean cost |
| --- | --- | --- | --- | --- |
| 0 | 48 | **0.514** | 2.42 | 1.05 |
| 1 | 48 | 0.436 | 2.50 | 0.92 |
| 2 | 48 | 0.253 | 2.46 | 0.97 |
| 3 | 48 | 0.031 | 2.63 | 0.92 |
| 4 | 44 | 0.028 | 2.82 | 0.94 |
| 5 | 44 | 0.063 | 3.50 | 1.16 |

- Experiment 0 is more informative than the rest on **47 of 48 tasks**; mean difference
  **+0.367 nats**.
- Costs are independent of position (log-normal draw), so this is **not** a cheap-first effect.
- The cause is in the generator: the truth's signature is the mixed-radix code of the
  hypothesis index, so low-order digits (early experiments) separate hypotheses first; and when
  joint outcome capacity is short, the capacity loop widens outcome counts starting at
  experiment 0. This is a **construction artefact**, not a property of fixed runbooks.
- The Phase 1 spec said the order was "neither helped nor sabotaged by construction". That
  statement is **wrong** for this benchmark and is corrected here.

Consequence: the original `scripted` baseline runs the most informative experiment first, every
time. It is closer to an oracle ordering than to a plausible developer checklist.

## 6. Which families and tasks carry the effect

Eval split, medium budget, declared-order advantage (`shuffled` BCCT − `scripted` BCCT):

| Family | Tasks | `scripted` | `shuffled` | `eig_cost_aware` | Order advantage |
| --- | --- | --- | --- | --- | --- |
| many-experiments | 2 | 2.722 | 3.864 | 2.545 | **+1.142** |
| many-hypotheses | 2 | 2.001 | 2.723 | 1.998 | **+0.722** |
| balanced | 2 | 1.516 | 2.008 | 1.507 | +0.492 |
| high-cost-spread | 2 | 2.663 | 2.798 | 2.657 | +0.135 |
| skewed-prior | 2 | 1.948 | 2.072 | 1.948 | +0.123 |
| easy | 2 | 1.400 | 1.347 | 1.400 | −0.053 |
| flat-cost, hard, model-error, noisy, spiky-prior, very-noisy | 2 each | 2.100 | 2.100 | 2.100 | 0.000 |

These are descriptive: 2 tasks per family per split, no family-level intervals. Families with
many experiments or many hypotheses show the effect; families where the budget runs out before
any order matters show none (all BCCT values equal the budget).

Task-level fragility, per the pre-declared rule: the eval medium difference is +0.213; the
leave-one-task-out mean ranges over [+0.123, +0.227], and the most influential task
(`eval-many-experiments-00`) shifts it by 0.090, which is **42% of the mean**, below the 50% flag.
So it is **not** dependent on a single task. It is, however, concentrated: only 7 of 24 eval tasks
show a positive difference; the other 17 are unchanged because the budget or the threshold is
reached before order matters. This should be read as "order matters on a subset of tasks", not
"order matters everywhere".

## 7. Additional robustness checks

- **Does the cost-aware advantage survive random order changes?** Yes at medium and high budgets
  (eval medium +0.230 [+0.050, +0.484]; high +1.086 [+0.598, +1.663]). At the low budget it is
  +0.037 [0.000, +0.111] and inconclusive, consistent with the Phase 1 claim that small budgets
  leave little room for selection to matter.
- **Does experiment order affect families differently?** Yes, see §6. The effect is absent where
  the budget ends the episode first, and largest in `many-experiments` and `many-hypotheses`.
- **Does the result depend on a few tasks?** No by the pre-declared rule, but it is concentrated
  in 7 of 24 tasks (§6).
- **Does the benchmark introduce unintended policy advantages?** Yes. It advantages any policy
  that runs low-indexed experiments first. This affects `scripted`, and also `eig_cost_blind`
  and `falsification`, which break ties by declared order. It does not invalidate the Phase 1
  comparison of `eig_cost_aware` against `random`, but it does mean the `scripted` baseline was
  too strong, and the Phase 1 statement about construction was incorrect.

## 8. Verdict

- **Order bias detected.** On the held-out split at the medium budget, the declared order beat a
  random permutation of itself by +0.213 BCCT (95% CI [+0.049, +0.438]). At high budget the gap
  is +1.047 [+0.584, +1.580]. At low budget it is inconclusive.
- The parity between `eig_cost_aware` and `scripted` in Phase 1 is therefore **partly an artefact
  of the benchmark construction**. The fairer statement is: against a non-adaptive baseline that
  gets a random order, the cost-aware selector wins at medium and high budgets.
- Phase 1's confirmatory result is **not** revised. `eig_cost_aware` vs `random` still holds at
  +0.235 BCCT. The "does not beat a fixed order" statement stands, with the added explanation.
- A random fixed order is no better than per-step random choice in this benchmark. Only the
  specific generator order helps.

## 9. Limitations

1. Exploratory: designed after the Phase 1 result was known, so it cannot confirm a new
   hypothesis. It tests one alternative explanation (position bias).
2. One shuffled baseline is not every fair baseline. A cost-sorted or difficulty-sorted order
   could give a different answer.
3. The effect is measured on 24 eval tasks per budget; the medium-budget interval is wide
   ([+0.049, +0.438]) and the result is concentrated in 7 tasks.
4. The construction check uses each policy's own likelihood model, which is corrupted in the
   `model-error` family. The position trend is nonetheless identical in kind across families.
5. The environment remains synthetic. Nothing here is evidence about real debugging.
6. Correcting the generator (for example, by randomising the position of the capacity widening)
   would change every task and is a Phase 2 decision, not part of this investigation. No task was
   changed.

## 10. Reproduction

```bash
export PYTHONPATH=src
python -m unittest discover -s tests -t .        # 159 tests
python -m chaosmind order-bias --splits dev,eval --budgets low,medium,high \
    --replicates 30 --out experiments/phase1_1 --run-id followup-2026-12-12
```

Files: `runs.csv` (17,280 rows, with `declared_order`), `summary.json`, `analysis.json`
(all cells, comparisons, per-task differences, influence, construction check),
`order_bias.md`, `manifest.json`.
