# Research Gaps and Defensible Opportunities

**Reviewed:** 2026-12-11. Eight opportunities, each with the eight required fields. Ranking is my
own judgement **[A]**, scored on significance, feasibility, originality and zero-budget potential
(1–5 each, 20 max). Nothing here is claimed as novel; each entry states the existing work it must be
compared against.

---

## G1 — Budgeted, query-targeted experiment selection for executable software hypotheses

1. **Research problem.** Given a software or AI-workflow failure, a set of competing explanations,
   and a fixed budget of executable experiments (tests, reruns, perturbations, fault injections),
   which experiment should run next to identify a reliable fix with the fewest runs?
2. **Existing approaches.** Bayesian experimental design and expected information gain [R24][R26];
   design for a target query under a budget [R37][R38]; submodular greedy design [R36]; information-
   directed sampling [R31]; classical active learning [R28][R42].
3. **Specific limitation.** The information-theoretic design literature assumes a parametric
   probabilistic model with a differentiable or simulable likelihood. Software hypotheses are not
   parameters: they are executable alternatives with noisy pass/fail outcomes and measured costs.
   The systems literature that does select experiments (LDFI [R46], Legolas [R48], Anduril [R49])
   uses falsification, state coverage or feedback ranking, with no information-theoretic objective
   and no explicit heterogeneous cost model.
4. **Proposed CHAOSMIND contribution.** A selector that scores candidate experiments by estimated
   information about the *decision* (which explanation to act on) divided by measured cost, over a
   finite, executable hypothesis set, with the estimator's own cost reported.
5. **Foundation.** `EIG(e) = I(h; o | e) = H(h) − E_{o}[H(h|o,e)]`, decision-targeted as in [R38],
   with a ratio or knapsack objective [R30][R34] and submodular greedy where the set function allows
   [R36]. Estimate `p(o|h,e)` by sampling runs; estimate `H(h|o,e)` from a calibrated posterior over
   the finite hypothesis set.
6. **Validation.** Pre-registered comparison on fixed task sets at several budgets: experiments to a
   verified fix, cost-normalised, with survival analysis and confidence intervals. Baselines: random,
   scripted order, greedy-fix, cost-blind EIG, LDFI-style falsification, `ddmin` [R65].
7. **Required benchmark.** A set of small repositories or agent workflows with (a) a known ground-truth
   cause, (b) several plausible wrong causes, (c) executable checks, (d) measured per-experiment cost.
   Build from SWE-bench-style tasks [R81] and flaky-test corpora [R89][R94], with hidden holdouts.
8. **Risks.** (a) The EIG estimate may cost more than the experiments saved — a real risk given
   [R26][R27]. (b) At low budgets, selection may lose to random, as documented in active learning
   [R42][R43][R44]. (c) The hypothesis set may be the dominant factor, making the selector look good
   or bad for the wrong reason.

**Score:** significance 5, feasibility 5, originality 3, zero-budget 5 → **18**

## G2 — Information-guided perturbation design for AI-agent workflow failures

1. **Research problem.** When a multi-agent workflow fails, which perturbation or test should be run
   next to discriminate between competing failure explanations?
2. **Existing approaches.** Failure taxonomies [R63]; trace-level error localisation [R64]; general
   agent benchmarks [R81][R82][R84]. All are observational: they read traces.
3. **Specific limitation.** No intervention design exists for agent failures. Taxonomies label what
   went wrong; they do not say what to change and re-run to find out which label is right. Localisation
   is stated to be hard: traces average over 200k tokens and current models perform poorly [R64].
4. **Proposed contribution.** Treat an agent run as an experiment: a perturbation (prompt variation,
   tool stub, injected latency, context truncation) is the intervention, and the outcome is a scored
   trace. Select perturbations by expected reduction in uncertainty over the failure taxonomy.
5. **Foundation.** Same EIG machinery as G1, with the hypothesis space given by a published taxonomy
   [R63] and the outcome a categorical trace label. Small, finite, enumerable — a good first test bed.
6. **Validation.** Injection-based ground truth: take runs with a known injected cause, hide the label,
   and measure how many perturbations the selector needs to identify it, against random and against
   a taxonomy-guided heuristic.
7. **Required benchmark.** An agent-failure corpus with injected, labelled causes and reproducible
   runs. Can start from public agent traces [R63][R64]; must be built, not assumed.
8. **Risks.** (a) Agent non-determinism may swamp the signal — flaky outcomes make mutual information
   noise-dominated. (b) The taxonomy may not match real causes. (c) Cost per run is high, which limits
   the number of trials a zero-budget project can do.

**Score:** significance 5, feasibility 3, originality 5, zero-budget 3 → **16**

## G3 — An audit-first evidence protocol for automated engineering claims

1. **Research problem.** How can an automated system's claims be audited without re-running
   everything, when the system chooses what to report?
2. **Existing approaches.** Pre-registration in empirical science; provenance standards [R76];
   experiment tracking by convention; refutation tests in causal inference [R57].
3. **Specific limitation.** [R19] shows that manuscript-level auditing is near chance, while
   execution logs raise detection substantially; and that systems exhibit post-hoc selection bias by
   using rewards that observe held-out performance. Existing formats record runs, not whether a claim
   was pre-registered, or whether the reported run was selected after the fact [R69][R70][R76].
4. **Proposed contribution.** A record format where every claim carries: pre-registered prediction,
   the full set of runs (including abandoned ones), the selection rule used, and an audit status.
   Plus a reported measurement of how much selection bias the format exposes.
5. **Foundation.** Statistics: multiple-comparison control, sequential testing, and holdout design.
   Not a new algorithm; a protocol with measurable effects.
6. **Validation.** Replay logs from an existing open system [R9][R10][R12] if available, and measure
   which documented failure modes [R19] become detectable from the record alone.
7. **Required benchmark.** A log corpus with known selection bias, synthetic if necessary, plus one
   real system's logs.
8. **Risks.** (a) The contribution may be judged infrastructure, not research. (b) Requires access to
   logs that may not exist publicly. (c) Effect may be obvious once stated — a real risk.

**Score:** significance 4, feasibility 4, originality 3, zero-budget 4 → **15**

## G4 — When does falsification beat information gain?

1. **Research problem.** In software diagnosis, is selection by logical falsification [R46] or by
   expected information gain better, and under what conditions?
2. **Existing approaches.** LDFI proves completeness relative to a fault model and reports large
   savings over random [R46]; EIG has theoretical support [R24][R26][R36] but documented estimation
   problems [R27][R29].
3. **Specific limitation.** No head-to-head comparison exists. Each family is evaluated in its own
   setting with its own baselines. Nobody reports where one dominates.
4. **Proposed contribution.** A controlled comparison with a formal characterisation: falsification
   is preferable when the hypothesis set is closed and the fault model is sound; EIG is preferable
   when hypotheses are probabilistic, costs are heterogeneous, and the model is misspecified.
5. **Foundation.** Decision theory: both rules are scoring functions over experiments; compare by
   regret, not by information. Submodularity analysis [R36] versus SAT-based rule-out [R46].
6. **Validation.** Simulation with a known generative model (to get ground truth cheaply), then a
   replication on a real system.
7. **Required benchmark.** A simulator with controllable hypothesis-set size, cost spread and outcome
   noise — cheap and zero-budget. Then one real microservice system [R92][R93].
8. **Risks.** (a) Result may be "it depends", which is honest but hard to publish. (b) Building a
   faithful simulator is itself the hard part.

**Score:** significance 4, feasibility 5, originality 4, zero-budget 5 → **18**

## G5 — The cold-start boundary for experiment selection in engineering

1. **Research problem.** At what budget does information-guided selection stop beating random in
   engineering tasks, and why?
2. **Existing approaches.** Active-learning studies document the failure at small budgets [R42][R43]
   and a phase transition between regimes [R44].
3. **Specific limitation.** These results are from classification and annotation, not from engineering
   experiments with heterogeneous costs and structural hypotheses. The boundary is unknown for our
   setting.
4. **Proposed contribution.** A measured boundary curve (budget vs. advantage over random) for
   engineering tasks, plus a cheap diagnostic that predicts which regime a new task is in.
5. **Foundation.** Sample-efficiency analysis; estimand of interest is experiments-to-threshold. A
   diagnostic could be built on prior entropy and outcome-noise estimates.
6. **Validation.** Sweep budgets on several task classes and fit the boundary; test the diagnostic on
   held-out tasks.
7. **Required benchmark.** Several task classes with different cost spreads and noise levels. Small,
   cheap tasks suffice.
8. **Risks.** (a) The result may simply replicate [R44] — low originality. (b) Requires many runs to
   get tight intervals.

**Score:** significance 3, feasibility 5, originality 3, zero-budget 5 → **16**

## G6 — Measured cost models for engineering experiments

1. **Research problem.** Can the cost of an experiment be predicted well enough to make cost-aware
   selection work, and does the prediction stay valid over time?
2. **Existing approaches.** Cost modelled as an uncertain quantity in Bayesian optimisation
   [R26][R30]; budget-matched comparison in RE-Bench [R83]; cost scored in ScienceAgentBench [R85].
3. **Specific limitation.** No source found that learns an experiment-cost model for software tasks
   and measures its transfer or decay. Cost is either assumed or measured post hoc.
4. **Proposed contribution.** A cost model from run logs (features: test count, build size, timeout,
   token use), with a measured calibration error and a documented decay rate.
5. **Foundation.** Regression with quantile or distributional output; cost enters the selector as
   expected cost with variance.
6. **Validation.** Predict-then-measure on held-out runs; report calibration and how selection quality
   degrades with cost-model error.
7. **Required benchmark.** A log corpus from CI runs or from the project's own experiments.
8. **Risks.** (a) Cost may be so variable that prediction is useless. (b) Optimising cost predictions
   invites Goodhart behaviour in the selector [R77].

**Score:** significance 3, feasibility 4, originality 4, zero-budget 5 → **16**

## G7 — Structural priors from code for the hypothesis space

1. **Research problem.** Where does the prior over hypotheses come from, and how sensitive is
   selection to it?
2. **Existing approaches.** Prior sensitivity of EIG rankings is documented, with a robust variant
   [R29]; structure learning uses sparsity priors [R53]; causal discovery from code is used in
   fault injection [R49].
3. **Specific limitation.** Prior construction is usually hand-specified. In software, the code and
   history contain usable structure (call graph, change history, test coverage), but no source found
   builds a hypothesis prior from it and measures the effect on selection.
4. **Proposed contribution.** A prior built from repository signals, plus a robustness measurement
   under prior perturbation, using the ambiguity-set idea [R29].
5. **Foundation.** Bayesian prior construction; KL-ball robustness [R29]; graphical structures from
   static analysis [R49].
6. **Validation.** Compare selection quality with a hand prior, a flat prior and the structural prior;
   then perturb each and measure rank stability.
7. **Required benchmark.** Repositories with ground-truth causes; can reuse G1's benchmark.
8. **Risks.** (a) Structural signals may be weak. (b) Results may not transfer across languages or
   frameworks.

**Score:** significance 4, feasibility 3, originality 4, zero-budget 4 → **15**

## G8 — A contamination-resistant, budget-matched benchmark for experiment selection

1. **Research problem.** How do we measure experiment efficiency without rewarding memorisation or
   cheap-but-wrong answers?
2. **Existing approaches.** SWE-bench [R81] and its curated variants; MLE-bench with leaderboard
   thresholds [R82]; RE-Bench with human budgets [R83]; ScienceAgentBench with expert validation and
   cost scoring [R85]; benchmark critique checklists [R87][R88].
3. **Specific limitation.** No benchmark measures *experiments-to-solution* as the primary metric
   under a cost budget with a protected holdout. Existing suites measure final success, sometimes with
   cost reported, but not selection quality.
4. **Proposed contribution.** Task format: hidden cause, executable checks, cost meter, holdout split,
   and a required log of all attempts. Metric: experiments-to-threshold and cost-to-threshold.
5. **Foundation.** Survival analysis over attempts; holdout design; pre-registration [R19].
6. **Validation.** Build 20–40 tasks, run three baseline selectors, and confirm the benchmark
   discriminates them with acceptable variance.
7. **Required benchmark.** The benchmark is the deliverable; tasks drawn from existing suites plus
   new ones written by the author.
8. **Risks.** (a) High build cost. (b) Tasks may be too easy or too hard. (c) Contamination cannot be
   fully controlled when tasks come from public repositories.

**Score:** significance 5, feasibility 2, originality 4, zero-budget 3 → **14**

---

## Ranking

| Rank | Gap | Score | Why |
| --- | --- | --- | --- |
| 1 | G1 Budgeted query-targeted selection | 18 | Clear gap, cheap to test, strong baselines exist |
| 2 | G4 Falsification vs information gain | 18 | Sharp question, simulation gives ground truth cheaply |
| 3 | G2 Agent perturbation design | 16 | Largest genuine gap, but expensive and noisy |
| 4 | G5 Cold-start boundary | 16 | Cheap, useful, low originality |
| 5 | G6 Measured cost models | 16 | Enabling work, low risk, moderate value |
| 6 | G3 Audit-first evidence protocol | 15 | Addresses documented failure mode, may read as engineering |
| 7 | G7 Structural priors from code | 15 | Interesting, needs G1 first |
| 8 | G8 Benchmark | 14 | Highest value long term, too costly to start with |

## Sequence recommendation

**[A]** G1 first, with G5 as a built-in boundary measurement and G6 as a supporting component. G4
second, because it disciplines the claim. G2 third, as the transfer test. G3 must run from the first
experiment, or the results will not be auditable. G7 and G8 come after there is a working loop.

## What must not be claimed

- Do not claim expected information gain, Bayesian experimental design, submodular design, or
  bandits as new. All are established [R24][R25][R31][R34][R36].
- Do not claim that selecting by information gain reduces experiments in general. That is
  contradicted for low budgets [R42][R43][R44].
- Do not claim a universal problem representation. The evidence is against it [R70][R73][R76][R85].
