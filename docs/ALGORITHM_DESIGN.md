# Algorithm design

## 1. What is computed

The hidden state is a finite set of explanations `H = {h_1 … h_n}` with a prior `p(h)`. For an
experiment `e` the outcome `o` has a modelled likelihood `p(o | h, e)`. The posterior is updated
by Bayes' rule after each observation.

All probabilities are carried as a normalised vector, and updates are done on log weights with a
floor of `1e-300` (see `hypotheses/posterior.py`). The floor keeps hypotheses that are observed to
be very unlikely at a tiny positive value instead of exactly zero, so a later observation can
revive them. If an observation has zero probability under *every* hypothesis, the update raises an
error instead of returning nonsense.

## 2. Expected information gain

```
EIG(e) = H(h) − E_{p(o|e)}[ H(h | o, e) ]
       = I(h ; o | e)
```

This is Lindley's 1956 definition. It is prior art and the project does not claim it. See
`research/prior_art/EXPERIMENT_SELECTION_REVIEW.md` and references R24–R31.

Implementation (`inference/eig.py`):

1. Compute `p(o|e) = Σ_h p(h) p(o|h,e)` for every outcome.
2. For each outcome, compute the exact posterior and its entropy.
3. Average the entropy over outcomes and subtract from the prior entropy.

The result is clamped at zero to absorb floating-point drift.

### 2.1 Why the exact form is used

The hypothesis set is small (≤ 12) and the outcome space is tiny (≤ 4), so the expectation is
computed in closed form. No sampling is needed, and the selector's cost is a few microseconds per
experiment.

Sampling estimators are still implemented, because the error of the estimator is itself a
research question:

| Function | Properties |
| --- | --- |
| `sample_plugin_eig` | Sample the outcome, compute the exact posterior entropy, average. Error is pure sampling error. |
| `nested_mc_eig` | The classic nested Monte Carlo estimator. Biased at finite inner sample counts; with very few inner draws it over-estimates. |

The test suite compares both against the exact value on small cases, which is the "reference
calculation" the design calls for. The estimator's own cost is not hidden: the wall-clock time
spent inside `policy.select` is recorded per step and reported separately from experiment cost.

## 3. How cost enters

```
score(e) = EIG(e) / c(e)          (cost-aware)
score(e) = EIG(e)                 (cost-blind)
```

with `c(e) ≥ 1e-6` so a free experiment cannot divide by zero.

**The ratio is not assumed to be optimal.** It is myopic and, under heterogeneous costs, it can be
arbitrarily worse than an optimal non-myopic policy (R30). It is used because it is the simplest
defensible cost-aware rule and because the benchmark is meant to show where it fails, not to
prove that it wins. Known failure modes:

- It over-prefers cheap, weak experiments late in a run, when a single decisive experiment would
  finish the task.
- It ignores that an experiment changes what later experiments can reveal.
- It inherits every error in the cost estimate. Here the cost is exact, which flatters it. A cost
  model with quantile error (gap G6) would degrade it.

Two objectives are implemented:

- **Hypothesis-targeted** — `I(h ; o | e)`, used by the six registered policies.
- **Decision-targeted** — `I(action ; o | e)`, used by the exploratory
  `eig_decision_cost_aware` policy. Because an action groups several explanations, this quantity is
  never larger than the hypothesis-targeted one (data-processing inequality), and it is cheaper to
  estimate when the action partition is coarse.

## 4. Greedy-fix

```
score(e) = Σ_h p(h) · P(fix works | h, e)
```

This maximises the immediate chance that the experiment resolves the failure. It is deliberately
"smart but blind": it never looks at what the outcome would teach. The `P(fix works)` table is
supplied by the task and grows with cost, so the baseline prefers expensive experiments. That is a
plausible human strategy, and it is the main contrast H1′ is about.

## 5. Logical falsification

`falsification` keeps the set of explanations consistent with every observation. An explanation is
dropped when `p(observed outcome | h, e) < 0.5`. Among the survivors it picks the experiment whose
outcome distribution is least predictable under a uniform belief over that set — the experiment
that splits the survivors most evenly. Cost is used only to break ties.

### 5.1 Differences from LDFI (stated so the comparison is not overstated)

| LDFI (R46) | This policy |
| --- | --- |
| Builds a logical formula from the lineage of a successful execution | No lineage; a fixed explanation set |
| Uses a SAT solver for fault sets that falsify the formula | Eliminates by a likelihood threshold |
| Has a completeness guarantee relative to its fault model | No guarantee |
| Assumes deterministic outcomes | Assumes a noise level below the threshold |
| Cost-blind | Cost-blind in its score |

Consequences, measured rather than argued:

- Above the noise threshold, nothing is eliminated and the policy degrades to a partition search.
  With the 0.5 threshold this happens as soon as a single uncertainty outweighs the evidence.
- If the model and the observations contradict each other, no explanation survives; the policy
  falls back to the full set, which is honest and is recorded in the trace.

Falsification and information gain are not independent ideas. Falsification is information gain
with a hard-constrained, uniform belief over the surviving set. The benchmark therefore treats
their comparison as a question about *when* the hard constraint helps, not about two unrelated
methods.

## 6. The episode loop

```
posterior ← prior
while some experiment is affordable and steps < max_steps:
    choice ← policy.select(context)        # timed
    outcome ← environment.execute(choice)  # sampled from the TRUE model
    posterior ← Bayes(posterior, P(outcome | h, choice))
    if max(posterior) ≥ δ: stop("threshold")
```

Stopping uses only observable quantities. Whether the accepted explanation is *true* is measured
afterwards, by the evaluator. The stopping reasons are `threshold`, `prior_threshold`, `budget`,
`max_steps` and `no_experiments`.

## 7. Complexity

With `n` explanations, `m` experiments and at most `k` outcomes:

- one posterior update: `O(n)`;
- one exact EIG for one experiment: `O(n·k)`, since each outcome needs a posterior and an entropy;
- one selection: `O(m·n·k)`, dominated by the EIG sweep;
- one episode: `O(s·m·n·k)` for `s` steps.

Measured on this machine, the cost-aware selector spends about 0.15–0.25 ms per episode of
selection time. That is small compared with the synthetic experiment cost, which is why the
selection overhead cannot explain the differences in the results. In a real system the ratio would
be the other way round, and this is the most likely way the whole approach fails in practice
(gap G1, risk (a)).

## 8. Known limits of this implementation

1. One-step (myopic) selection. No horizon, no lookahead.
2. The likelihood model is fixed and, on most tasks, correct.
3. Costs are exact and known. No cost model, no cost uncertainty.
4. No submodular batch selection. Experiments are chosen one at a time.
5. The falsification threshold (0.5) is a modelling choice, not a derived value.
6. The environment is a categorical draw. No real code runs.
