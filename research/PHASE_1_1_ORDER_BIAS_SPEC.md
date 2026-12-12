# Phase 1.1 — Scripted Order Bias Investigation (exploratory design)

**Written:** 2026-12-12, before the Phase 1.1 study was run.
**Status:** **exploratory follow-up.** This is not part of the Phase 1 pre-registration and
cannot change the Phase 1 confirmatory result.
**Parent documents:** [PHASE_1_BENCHMARK_SPEC.md](PHASE_1_BENCHMARK_SPEC.md),
[PHASE_1_RESULTS.md](PHASE_1_RESULTS.md).

---

## 1. Why this study exists

Phase 1 found that the cost-aware information-gain selector beat `random` and `greedy_fix` on the
held-out split, but did **not** beat the `scripted` baseline (fixed declared experiment order):

- `eig_cost_aware` vs `scripted`, medium budget, eval split: +0.016 BCCT, 95% CI [−0.002, +0.048].

Before accepting "a fixed order is as good as information-guided selection", one alternative
explanation must be tested: the declared order may be unusually good **because of how the
benchmark is generated**, not because fixed orders are generally good. The generator has two
position-dependent features:

1. when the joint outcome capacity is too small, it widens outcome counts starting at the
   **first** experiment (`make_task`, the capacity loop);
2. the truth's signature is the mixed-radix code of the hypothesis index, so the low-order
   digits (early experiments) separate the hypotheses first.

If early experiments are more informative, a fixed order that starts at experiment 0 gains an
advantage unrelated to selection quality.

## 2. What is preserved

- Phase 1 results, `runs.csv`, `summary.json` and the pre-registered spec are not modified.
- The original six policies are not modified. `scripted` keeps its exact behaviour, and a test
  pins it.
- No task, budget, threshold or seed is changed.
- Git history is not rewritten.

## 3. New baseline: `scripted_shuffled`

A non-adaptive policy that follows a **random permutation** of the declared experiment order.

- The permutation is drawn once per episode from `SHA-256(episode seed, salt, task id)`, so the
  order is fixed for the episode and exactly reproducible from the recorded seed.
- The policy is stateless: it recomputes the same permutation on every call. Nothing carries over
  between tasks. It has no reference to a task, an environment or a ground truth; it sees only the
  same `SelectionContext` as every other policy plus the episode seed.
- If the next entry in the permuted order does not fit the remaining budget, it skips to the next
  affordable entry, exactly as `scripted` does. Budget enforcement is unchanged and is done by the
  runner, not the policy.
- The generated order is written to the run trace: `Episode.policy_order` and the
  `declared_order` column of `runs.csv`.

`scripted_shuffled` is registered as a **follow-up** policy. It is not in the pre-registered six,
not in the exploratory Phase 1 policy set, and it is not part of the default `run` policy list.

## 4. Design

| Item | Value |
| --- | --- |
| Tasks | the existing 48 tasks (24 dev, 24 eval), unchanged |
| Budgets | the existing low 15%, medium 35%, high 65% of total task cost |
| Replicates | 30 per (task, policy, budget) |
| Delta | 0.8, unchanged |
| Policies | `scripted`, `scripted_shuffled`, `eig_cost_aware`, `random` |

Runs: 48 × 3 × 4 × 30 = **17,280**. Seeds are derived exactly as in Phase 1 from
(task seed, task id, policy name, budget level, replicate index).

Only these four policies are rerun. The other Phase 1 policies are not needed for this question
and their Phase 1 results stand.

## 5. Metrics

- **BCCT** (primary): budget-censored cost to threshold. Unresolved runs are charged the full
  budget.
- Diagnosis accuracy, solution accuracy, resolved rate, experiments used, cost spent, selection
  overhead.
- Per-task paired differences, percentile bootstrap over tasks, 10,000 resamples, 95%.
  The unit of replication is the task, as in Phase 1.

## 6. Pre-declared readings

Each difference is oriented so that **positive means the first policy is better**.

1. **Order bias is detected** if, on the eval split at the medium budget, the paired BCCT
   difference `scripted − scripted_shuffled` has a 95% interval that excludes zero and is
   positive. If the interval contains zero, the study reports **no detectable order advantage**
   and does not claim one.
2. **The Phase 1 conclusion is unchanged** if the same comparison at low and high budgets points
   the same way. A sign flip between budgets is reported as a sign flip.
3. **The cost-aware advantage survives a fairer baseline** if, on the eval split at the medium
   budget, `eig_cost_aware − scripted_shuffled` has a 95% interval that excludes zero and is
   positive.
4. **Fragility flag:** if removing any single task changes the `scripted − scripted_shuffled`
   medium-budget eval mean by more than half of the full mean, the result is labelled
   *dependent on a small number of tasks*.
5. Per-family results are **descriptive only**. Each family has 2 tasks per split; no family-level
   intervals are used to claim effects.
6. The generator construction check reports the mean prior EIG by declared position and the
   number of tasks where experiment 0 is more informative than the rest. A position trend is
   reported as a property of the generator, not as a defect of the policies.

## 7. What this study cannot show

- It is exploratory. It was designed after the Phase 1 result was known, so it cannot confirm a
  new hypothesis.
- It tests one alternative explanation (position bias), not every way a generator can favour a
  policy.
- A random permutation is one fair baseline, not the only fair baseline. A cost-sorted order or
  a difficulty-sorted order would answer different questions.
- 24 tasks per split gives wide intervals; small effects will read as inconclusive.
- The environment remains synthetic.

## 8. Exact commands

```bash
export PYTHONPATH=src
python -m unittest discover -s tests -t .                     # full suite
python -m chaosmind order-bias --splits dev,eval \
    --budgets low,medium,high --replicates 30 \
    --out experiments/phase1_1 --run-id followup-2026-12-12
```

Outputs in `experiments/phase1_1/<run-id>/`: `runs.csv`, `summary.json`, `manifest.json`,
`analysis.json`, `order_bias.md`.

## 9. Amendments

| Date | Change | Reason |
| --- | --- | --- |
| 2026-12-12 | First issue | Design fixed before the Phase 1.1 run |
