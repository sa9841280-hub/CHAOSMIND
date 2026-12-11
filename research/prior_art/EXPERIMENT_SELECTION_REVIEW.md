# Area B — Intelligent Experiment Selection: Prior Art

**Reviewed:** 2026-12-11. **Scope:** information theory, expected information gain (EIG), Bayesian
experimental design (BED), active learning, bandits, RL for experiment selection, cost-aware
optimisation, uncertainty-guided exploration. **Base:** sources [R24]–[R45] plus [R46]–[R49].

Labels: **[E]** established finding · **[I]** implementation · **[A]** analysis · **[H]** hypothesis.

---

## 1. The direct answer to the question asked

**Can an algorithm select the next experiment to reduce uncertainty while minimising cost?**

**[E] Yes, and this is a mature field.** The objective, the algorithms, the bounds and the failure
modes are all published. The mechanism is not new, and CHAOSMIND must not present it as new.

**[E] What is *not* mature:** selecting experiments by information gain per unit cost inside a
software/AI-workflow engineering loop, where experiments are executable code runs, outcomes are
noisy, costs are measured wall-clock and token counts, and hypotheses are software faults rather
than model parameters. I found no peer-reviewed system that does this. **[A]** That is the gap that
survives the prior art.

## 2. The mathematics, as it stands

### 2.1 Expected information gain

**[E]** Lindley [R24] defined the information provided by experiment `e` as the expected
Kullback–Leibler divergence from prior to posterior, which equals the mutual information between
the latent quantity and the outcome:

```
EIG(e) = E_{p(o|e)} [ KL( p(h|o,e) || p(h) ) ]
       = I(h ; o | e)
       = H(h) - E_{p(o|e)}[ H(h | o, e) ]
```

**[E]** Every Bayesian design criterion is a special case of maximising an expected utility of the
experiment [R25]. The sequential, history-conditioned form is

```
EIG(e_t | h_{t-1}) = E_{ p(h|h_{t-1}) p(o_t | h, e_t, h_{t-1}) }
                     [ log p(o_t | h, e_t, h_{t-1}) / p(o_t | e_t, h_{t-1}) ]
```
and the non-myopic objective is the total over a horizon, `TEIG(π)` [R26].

**[E]** For the special case of a classifier's parameters, information gain reduces to a difference
of predictive entropies (BALD) [R28]. This is cheap and widely used, and it is the estimator most
likely to be adopted first in practice **[A]**.

### 2.2 How cost enters

**[E]** Three distinct formulations exist, and they behave differently [R26][R30][R34]:

| Form | Objective | Known behaviour |
| --- | --- | --- |
| Ratio / index | `max EIG(e) / c(e)` | Simple; myopic; can be arbitrarily inferior to the optimal non-myopic policy under a budget with heterogeneous costs [R30] |
| Constrained / knapsack | `max Σ EIG(e_i) s.t. Σ c(e_i) ≤ B` | Well-studied; greedy is near-optimal when EIG is submodular (1−1/e) [R36]; bandit-with-knapsack gives sublinear regret [R34] |
| Decision-theoretic | `max E[U(posterior)]` with cost inside `U` | Most general; needs a utility model and a cost model [R25][R30] |

**[E]** Information-directed sampling gives the cleanest statement of the underlying trade-off:
choose the action that minimises the ratio of squared expected regret to mutual information
[R31]. **[A]** This is structurally the same trade-off as EIG-per-cost, with regret instead of
information as the numerator. Any CHAOSMIND claim must explain why it is not a re-derivation of
this.

### 2.3 Estimation is the real cost

**[E]** Both `p(h|o,e)` and `p(o|e)` are usually intractable, so plain Monte Carlo fails; nested
Monte Carlo is biased at finite inner sample counts, and its error decays slowly with total
simulation cost [R26][R27]. **[E]** Variational and amortised estimators exist [R27], as do learned
design policies that produce designs in milliseconds [R26].

**[A]** Consequence for CHAOSMIND: any practical selector in our setting will spend most of its
compute on *estimating* information, not on the experiments. A cheaper surrogate — for example,
disagreement among candidate explanations — will often be the honest choice. The project must
report the cost of selection itself, or the "fewer experiments" claim is bought with more compute.

## 3. Active learning: the honest negative results

This is the most important section for H1, because it is where the naive version of H1 fails.

**[E]** In a careful comparison across datasets, standard active learning beat random sampling in
only 60.9% of cases, and transfer to a successor model beat random in only 37.5% of cases [R42].

**[E]** Most active-learning methods do not improve on random selection when the budget is very
small [R43].

**[E]** Strategy suitability depends on budget: uncertainty sampling suits high budgets, while
diversity/typicality suits low budgets [R44].

**[A]** Therefore H1 as written is **falsified in general form**: "selecting by expected information
gain reduces the number of experiments" is not true without conditions. It is true in some regimes
and false in others, and the boundary is documented.

**[A]** A defensible version of H1 must name the regime — enumerable hypothesis set, calibrated
prior, non-trivial cost spread, evaluator that is not itself the failure point — and must expect
the cold-start regime to behave like [R43][R44].

## 4. Bandits, budgets and exploration

- **[E]** Thompson sampling [R32] and UCB [R33] give logarithmic regret in the stationary case; both
  are established baselines and neither is "intelligent selection" in the information-gain sense
  **[A]**.
- **[E]** Bandits with knapsacks handle a global budget with sublinear regret against the best
  dynamic policy [R34]; the monograph [R35] is the accessible entry point.
- **[E]** Information-directed sampling optimises information per unit regret [R31].
- **[E]** Bootstrapped DQN shows randomised value functions give deep exploration [R45].
- **[A]** None of these models "an experiment that yields evidence about *which explanation is
  right*". They model reward. Mapping a software diagnosis problem onto reward is possible but
  discards the structure that makes information gain meaningful here.

## 5. Experiment design for causal structure learning (closest relative)

This is the most relevant body of work to CHAOSMIND, because it selects *interventions* to identify
a *structure*.

- **[E]** Under a budget of `k` non-adaptive single-variable interventions, the objective (expected
  number of edges whose direction is resolved) is **submodular**, so greedy achieves a (1−1/e)
  approximation, with an accelerated greedy variant [R36]. Extended treatment in [R41].
- **[E]** Design for a *target query* rather than the whole graph, under limits on samples and
  rounds, is tractable in the Bayesian setting (ABCD) [R37].
- **[E]** When variables are continuous and nonlinear, Bayesian optimisation can maximise a Monte
  Carlo estimate of EIG over an uncountable intervention space [R40].
- **[E]** EIG about the target causal query, rather than about the graph, is the better objective
  [R38]; active intervention targeting by cross-hypothesis disagreement is a cheaper proxy [R39].

**[A]** Two lessons transfer directly to CHAOSMIND:

1. **Target the decision, not the model.** [R37][R38] show that "information about everything" is
   the wrong objective; information about the query you must answer is better and cheaper. For
   CHAOSMIND the query is: *does this candidate fix meet the acceptance criteria, and which
   remaining hypothesis could still invalidate it?*
2. **Submodularity is the licence for greedy.** [R36] proves the property for a specific objective.
   CHAOSMIND must prove or measure it for its own, or drop the approximation guarantee.

## 6. Information-driven experiment selection in software systems

The nearest systems work does *not* use EIG, and this is important to state precisely.

- **[I]** Lineage-driven fault injection (LDFI, system MOLLY) turns the lineage of a successful
  outcome into a logical formula and asks a SAT solver for fault sets that would falsify it [R46].
  Selection is by *falsification of a derivation*, a hard constraint, not by expected information
  gain. It reports up to an order of magnitude fewer executions than random fault injection, and
  the guarantee is relative to the fault model it is given [R46].
- **[I]** LDFI's own follow-up work adapts it to a real production architecture and reports where
  the formal model strains against that architecture [R47].
- **[I]** Legolas infers abstract states from code and explores the injection space with a budgeted
  state round-robin policy [R48].
- **[I]** Anduril ranks candidate faults by a static causal graph plus feedback, and reproduced all
  22 sampled real failures at a median of 8 minutes, against 4 of 22 for the compared state of the
  art [R49].

**[A]** So: selection of failures worth injecting is an established idea in systems, with strong
empirical results, implemented by at least four different signals (logical falsification, abstract
state, feedback ranking, coverage). **None of them scores experiments by expected information gain
over a probabilistic hypothesis space, and none accounts for a heterogeneous execution-cost model
explicitly.** The gap is narrow but real. CHAOSMIND must compare against these methods, not against
random injection only.

## 7. Documented weaknesses of EIG-based selection

1. **[E]** Estimation is intractable in general; approximation error can dominate differences
   between experiments [R26][R27].
2. **[E]** Ranking by EIG is sensitive to the prior, and sampling error behaves like a perturbed
   prior [R29].
3. **[E]** Greedy one-step selection is myopic: today's experiment changes what later experiments
   can reveal [R26][R30]. For budgeted Bayesian optimisation, expected improvement per unit cost
   can be arbitrarily inferior to the optimal non-myopic policy [R30].
4. **[E]** Plug-in estimates from approximate bounds can be arbitrarily bad [R30][R34].
5. **[E]** Active learning can lose to random, especially at low budget [R42][R43][R44].
6. **[E]** Surrogate information is not decision value: parameter-level uncertainty can be
   irrelevant to the question asked [R37][R38].

## 8. Verdict for Area B

- **[E]** The algorithmic machinery exists and is mature.
- **[E]** The generic claim "information-guided selection reduces the number of experiments" is
  contradicted in documented regimes [R42][R43][R44].
- **[A]** The defensible contribution is not the objective. It is (a) an instantiation in a domain
  where hypotheses are executable and cheap, (b) an explicit measured cost model instead of an
  assumed one, (c) a decision-targeted (query-level) information objective, and (d) a reported
  negative-result boundary for when the selector loses to random.
- **[H]** A cost-aware, query-targeted selector beats scripted and greedy-fix baselines on software
  reliability tasks at medium budgets, and loses to random at very small budgets. This is the
  version worth testing.
