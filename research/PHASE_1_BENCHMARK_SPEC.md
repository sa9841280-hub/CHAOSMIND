# Phase 1 Benchmark Specification (pre-registration)

**Written:** 2026-12-11, before the held-out evaluation was run.
**Status:** pre-registered. The confirmatory run uses the settings below without change.
**Hypothesis under test:** H1′ in [../RESEARCH_CHARTER.md](../RESEARCH_CHARTER.md).

This document fixes the design before the numbers are known. Amendments are allowed, but they
are recorded at the bottom with the reason and the date, and a result produced under a later
design is reported as such.

---

## 1. Research question

> When does information-guided experiment selection outperform logical falsification and
> simpler selection strategies under heterogeneous experiment costs, outcome noise and
> different budgets?

The benchmark answers this for one narrow, controlled setting: diagnosing a software failure
from a finite set of competing explanations, with executable-but-simulated experiments that
have measurable costs.

## 2. Hypothesis

**H1′ (as registered).** On tasks with a finite set of competing, executable explanations, a
selector that ranks experiments by expected information about the decision per unit of measured
cost reaches a verified solution at lower cost than random, scripted-order and greedy-fix
selection at medium budgets, and does not beat random at very small budgets.

Two registered parts:

- **H1′a (medium budget):** the cost-aware selector spends less (budget-censored cost to
  threshold) than each baseline.
- **H1′b (small budget):** the cost-aware selector shows no advantage over random.

H1′b is a declared expected failure. Confirming it is a result.

## 3. What this benchmark is not

The environment is **synthetic**. It is a controlled first test of a mechanism, with a known
generative model. It says nothing directly about real software debugging, real CI systems or
real repositories. A positive result here is a licence to build a real task set, not evidence
about real systems.

The likelihood model is known to the selector on most tasks. One task family corrupts it
deliberately. This is stated because a selector with a correct model is in a favourable position
that a real system would not have.

## 4. Task generation

Each task contains:

1. a finite set of competing explanations (`n_hypotheses`, 4–12), each with an associated fix
   ("action"); some explanations share an action;
2. exactly one hidden true explanation, sampled from the task's own truth distribution;
3. a finite set of executable experiments (`n_experiments`, 4–12), each with 2–4 possible
   outcomes and a cost;
4. a likelihood table `P(outcome | explanation, experiment)`;
5. a categorical outcome noise level;
6. a reproducible seed; and
7. a confidence threshold (`delta`) that defines the stopping rule.

### 4.1 Generation rules

- The explanation set is given a mixed-radix signature code, so every pair of explanations is
  distinguishable by *some* experiment. The generator refuses to emit a task where two
  explanations are permanently identical.
- `difficulty` merges outcome classes on some experiments, which makes single experiments less
  discriminating. Merges that would create an indistinguishable pair are undone.
- `noise` spreads probability mass from the true outcome to the others.
- `model_error` corrupts a fraction of the *selector's* likelihood entries. The environment
  always samples from the uncorrupted table.
- `prior_misspecification` mixes the truth distribution towards uniform, so the world draws a
  cause that the selector's prior considers unlikely.
- Costs are log-normal with spread `cost_heterogeneity`; the mean is normalised to 1.0 inside a
  task, so cost units are comparable across tasks.
- `fix_success(h, e)` (the probability that running `e` and applying its action resolves the
  failure) grows with the experiment's cost. This gives greedy-fix a real signal while ignoring
  what an experiment would teach.

### 4.2 Families (12)

`easy`, `balanced`, `many-hypotheses`, `skewed-prior`, `spiky-prior`, `noisy`, `very-noisy`,
`flat-cost`, `high-cost-spread`, `model-error`, `hard`, `many-experiments`. The exact parameters
are in `src/chaosmind/benchmark/generator.py` (`FAMILIES`) and are copied into `summary.json`
for every run.

### 4.3 Sizes

- **dev:** 2 tasks per family = 24 tasks. Used for the pilot and for design decisions.
- **eval:** 2 tasks per family = 24 tasks, disjoint seeds. **Held out.** Used once, for the
  confirmatory run.

Total 48 tasks. The dev split was used during the pilot (see §11) and is reported separately for
transparency; it is not part of the confirmatory claim.

## 5. Experimental variables

| Variable | Levels |
| --- | --- |
| Split | dev (pilot), eval (confirmatory) |
| Policy | 6 pre-registered, see §6 |
| Budget | low, medium, high |
| Replicate seed | 30 per cell |
| Task family | 12, see §4.2 |

Task-level variables inside a family: explanation count, experiment count, prior shape, cost
heterogeneity, noise, difficulty, model error, prior misspecification (§4.1).

## 6. Selection policies (fixed set)

| Name | Rule | Uses cost | Uses information |
| --- | --- | --- | --- |
| `random` | Uniform among affordable experiments | no | no |
| `scripted` | Declared order, first affordable first | no | no |
| `greedy_fix` | argmax Σ p(h)·P(fix works \| h, e) | no | no |
| `eig_cost_blind` | argmax EIG(e) | no | yes |
| `eig_cost_aware` | argmax EIG(e)/cost(e) | yes | yes |
| `falsification` | Eliminate inconsistent explanations (likelihood < 0.5); split survivors most evenly | tie-break only | yes |

Exploratory, **not** part of the registered comparison: `eig_decision_cost_aware`
(EIG about the action to apply, per unit cost). It is reported in its own table and is never
pooled with the six.

Every policy receives the same `SelectionContext`: the same prior, the same likelihood model, the
same observations, the same remaining budget and the same experiment costs. The hidden
explanation is not reachable from the context, and a test enforces that.

The `falsification` policy is a **simplified** logical falsification baseline, not LDFI. It has no
lineage formula, no SAT solver and no completeness guarantee. This is stated wherever its results
appear.

## 7. Budget levels

A budget is a fraction of the cost of running **every** experiment in the task once:

| Level | Fraction | Why |
| --- | --- | --- |
| low | 15% | 1–2 experiments: the cold-start regime H1′b is about |
| medium | 35% | The regime H1′a is about |
| high | 65% | Enough to resolve most tasks, not enough to run everything |

A fraction of 1.0 was rejected during the pilot: every policy could then run the whole set, and
the comparison saturated.

Budgets are matched within a task: all policies on a task face the same number. The threshold
`delta` is 0.8.

## 8. Metrics

**Primary: BCCT — budget-censored cost to threshold.**

- If the posterior mass on the true explanation reaches `delta`, BCCT is the experiment cost spent
  up to that step.
- Otherwise BCCT is the full budget, because the run spent its budget without resolving the task.

Lower is better. Censoring is conservative: a wrong early stop is charged the whole budget, so a
policy cannot gain by guessing.

**Secondary:**

| Metric | Definition |
| --- | --- |
| Diagnosis accuracy | MAP explanation equals the true explanation at stop |
| Solution accuracy | MAP action equals the true action |
| Resolved rate | Fraction of runs that reached the threshold on the truth |
| Experiments used | Count of experiments executed |
| Cost spent | Sum of experiment costs (≤ budget by construction) |
| Selection overhead | Wall-clock seconds spent inside `policy.select`, reported separately |
| Calibration | Predicted EIG of the chosen experiment against observed entropy reduction |
| N_δ | Experiments until the truth's posterior reached `delta` (censored) |

## 9. Repetition and seeds

- 30 replicates per (task, policy, budget) cell.
- A replicate seed is derived by SHA-256 from `(task seed, task id, policy name, budget level,
  replicate index)`. Two policies therefore get unrelated outcome streams, and any policy can be
  replayed exactly from its recorded seed.
- Task ids and seeds are fixed by `BENCHMARK_SEED = 20260101`.

## 10. Exclusion rules

Fixed before the run:

1. A run that raises an error is kept in `runs.csv` with `stop_reason=error` and is counted as a
   **failure to resolve**, never dropped and never silently retried.
2. A run with `stop_reason=prior_threshold` (the prior already exceeded the threshold) has zero
   experiments and zero cost. It is kept, because removing it would bias cost downwards.
3. No task is removed after its results are seen. Tasks were generated before any run.
4. No replicate is removed for an unfavourable outcome.

## 11. Pilots and the changes they caused

The pilot ran on the **dev** split only. Two design faults were found and fixed **before** this
document was written and before any held-out run:

1. Budgets were defined as multiples of the mean experiment cost (2, 6, 15). The highest exceeded
   the total cost of the whole task, so no policy could be distinguished at that level. Changed to
   fractions of the total cost (15%, 35%, 65%).
2. `delta = 0.9` was unreachable on most tasks with up to 12 explanations and noise. On the dev
   split at high budget, resolution was 22.9% at 0.9 and 39.4% at 0.8. Changed to 0.8.

No policy was changed after the pilot. No task was changed after the pilot.

## 12. Statistical analysis

- Unit of replication: the **task**. Replicates within a task are averaged first, so 24 task-level
  values are compared, not 720 run-level values.
- Intervals: percentile bootstrap over tasks, 10,000 resamples, fixed bootstrap seed, 95%.
- Comparisons: paired by task. The difference between two policies is computed per task before
  resampling.
- **One primary test is pre-registered:** `eig_cost_aware` versus `random`, medium budget, BCCT, on
  the eval split. Its interval is the confirmatory result.
- All other comparisons are secondary and are reported without multiplicity adjustment. They are
  reported as estimates with intervals, not as confirmed effects. The number of secondary
  comparisons is stated in the results document.
- A difference whose interval contains zero is reported as inconclusive, whatever its sign.

## 13. Success and refutation criteria

**H1′a is supported if**, on the eval split at medium budget, the paired BCCT advantage of
`eig_cost_aware` over `random` has a 95% interval that excludes zero, and its sign is positive
(the selector spends less). A win on accuracy without a cost advantage is not support for H1′a,
because H1′a is a claim about cost and experiments.

**H1′a is refuted if** the interval contains zero, or its sign is negative.

**H1′b is supported if** at the low budget the same comparison's interval contains zero or is
negative.

**The result is reported as mixed** if H1′a is supported and H1′b is refuted, or the reverse. A
mixed result is not retold as a win.

**The whole hypothesis is untested** if the primary comparison cannot be computed (for example,
if the run fails). A failed run is reported as a failed run.

## 14. Known limitations, accepted in advance

1. Synthetic tasks, one author, one generator. Overfitting to the family design is possible and is
   not excluded by a held-out split of the same generator.
2. The selector usually has the correct likelihood model, which flatters information-based
   policies.
3. 24 eval tasks give wide intervals. Small true effects will read as inconclusive.
4. The falsification baseline is simplified relative to LDFI, so a win over it is a weak claim.
5. Wall-clock selection overhead is measured on one machine and will not transfer exactly.
6. The benchmark cannot show that the same ordering holds for real repositories.

## 15. Exact commands

```bash
# from the repository root, with Python 3.10 or newer
export PYTHONPATH=src                      # Windows cmd: set PYTHONPATH=src
python -m unittest discover -s tests -t .  # 138 tests
python -m chaosmind run --splits dev,eval --replicates 30 --out experiments/phase1
python -m chaosmind report --results experiments/phase1/<run-id> --out experiments/phase1/<run-id>/report.md
```

## 16. Amendments

| Date | Change | Reason |
| --- | --- | --- |
| 2026-12-11 | First issue of this document | Pre-registration before the held-out run |
