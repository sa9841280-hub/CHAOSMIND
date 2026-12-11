# Research Findings — Phase 0

**Date:** 2026-12-11. **Scope:** synthesis of [Area A](prior_art/AUTONOMOUS_DISCOVERY_REVIEW.md),
[Area B](prior_art/EXPERIMENT_SELECTION_REVIEW.md),
[Area C](prior_art/CAUSAL_ENGINEERING_REVIEW.md),
[Area D](prior_art/GENERAL_ENGINEERING_REVIEW.md),
[the landscape](prior_art/COMPETITIVE_LANDSCAPE.md) and [the gaps](prior_art/RESEARCH_GAPS.md).

**Evidence labels:** **[E]** established · **[I]** implementation · **[A]** my analysis ·
**[H]** hypothesis.

**No experiment was run for this document.** Nothing here is a measured result.

---

## 1. Findings that change the project

**F1. The central mechanism is not new. [E]**
Expected information gain, Bayesian experimental design, cost-aware optimisation and submodular
budgeted design are mature, with proofs and standard baselines [R24][R25][R26][R30][R31][R36]. The
project must cite them as prior art in every claim.

**F2. The generic form of H1 is contradicted by published results. [E]**
Active learning beat random sampling in about 61% of cases in one careful study, and transfer beat
random in about 38% [R42]; most methods fail to beat random at very small budgets [R43]; the useful
strategy depends on the budget regime [R44]. A claim with no budget condition is therefore not
defensible.

**F3. Experiment selection in software is already studied, but not by information gain. [I]**
LDFI selects fault injections by logical falsification [R46], Legolas by inferred abstract states
[R48], Anduril by feedback ranking [R49], and delta debugging by halving [R65]. Each reports large
savings over random. None of them uses an information-theoretic objective or an explicit
heterogeneous cost model.

**F4. The strongest autonomous-science systems have the weakest self-assessment. [E]**
A-Lab's claimed discoveries were substantially withdrawn after reanalysis [R5][R6]; AI-scientist
systems show benchmark gaming, undocumented data handling and post-hoc selection [R19]; manuscript
auditing is near chance while log-level auditing is much better [R19]. Hypothesis generation is not
the bottleneck. **Evidence handling is.**

**F5. A universal representation is not available. [E]**
The literature converged only on a thin core (instance, algorithm, measure, provenance)
[R66][R68][R76]. Thick schemas stay domain-bound because objectives are incommensurable [R73] and
because any universal metric becomes a target [R77][R78].

**F6. Cost is a first-class measurement, not a footnote. [E]**
Accuracy-only evaluation lets cost grow without bound [R87]; budget-matched comparison changes the
conclusion about agent capability [R83]; ScienceAgentBench scores cost explicitly [R85].

**F7. The nearest unexplored intersection. [A]**
Information-gain selection exists in causal design [R37][R38]; experiment selection exists in
software [R46][R48][R49]; the two have not been joined, and the software side lacks an explicit cost
model. That intersection is small enough to test on one machine and specific enough to defend.

## 2. Critical assessment of H1

**Current H1:** *"An information-guided experimental intelligence system can identify reliable
engineering solutions with fewer experiments by selecting experiments according to expected
information gain, execution cost and uncertainty."*

### 2.1 Verdict

**[A] Revise and narrow. Do not retain as written. Do not reject.**

- As written it is not falsifiable: "information-guided", "reliable" and "fewer" are undefined, and
  no regime is named. [R42][R43][R44] show the general statement is false in some regimes.
- The underlying mechanism is sound and well-founded, so rejection would be wrong.
- A narrowed version is testable with one laptop and existing benchmarks.

### 2.2 Revised hypothesis (H1′)

> On software and AI-workflow reliability tasks that have a finite set of competing, executable
> explanations, a selector that ranks candidate experiments by expected information about the
> *decision* per unit of *measured* cost reaches a verified solution in fewer experiments than
> random, scripted-order and greedy-fix selection at medium budgets, and does not beat random at
> very small budgets.

Two parts, both falsifiable. The second part is an expected failure, declared in advance.

### 2.3 Formal statement

Let `H = {h_1..h_n}` be a finite set of competing explanations with prior `p(h)`. Let `E` be the set
of available experiments, `c(e) > 0` the measured cost, and `o ∈ O(e)` the outcome.

```
EIG(e)     = I(h ; o | e) = H(h) − E_{p(o|e)}[ H(h | o, e) ]
score(e)   = EIG(e) / c(e)                    (ratio form)
           or  max Σ EIG(e_i)  s.t.  Σ c(e_i) ≤ B   (budgeted form)
decision-targeted variant:
EIG_q(e)   = I(q ; o | e),  q = the action-relevant query (which fix to apply)
```

Test statistic: `N_δ(π)`, the number of experiments until the posterior mass on the true explanation
exceeds `δ`, or until an accepted fix is found. Compare `N_δ` across policies at matched budgets.

### 2.4 Assumptions that must hold

1. The explanation set is finite and enumerable before the run.
2. A likelihood or simulator for `p(o | h, e)` exists, even if approximate.
3. Outcomes are stable enough that information is not dominated by noise.
4. Cost is measurable and varies across experiments by enough to matter.
5. The acceptance criterion is fixed before the run and is not produced by the system under test.
6. The EIG estimator's error is small compared with the differences between experiments.

### 2.5 Conditions that invalidate it

- Very small budgets, where priors and uncertainty estimates are unreliable [R43][R44].
- Flaky outcomes, where mutual information is dominated by noise [R89][R90].
- Prior misspecification: EIG rankings are prior-sensitive [R29].
- Strong myopia effects: one-step selection can be far worse than a non-myopic policy [R26][R30].
- Estimator error larger than between-experiment differences [R26][R27].
- Success defined by a self-produced evaluator, which is the documented failure mode [R6][R19].

### 2.6 Required baselines

| Baseline | Why |
| --- | --- |
| Random selection | The honest floor; documented to be hard to beat [R42][R43] |
| Scripted order | What practitioners actually do |
| Greedy-fix (max immediate P(fix)) | The obvious "smart" alternative |
| Cost-blind EIG | Isolates the effect of the cost term |
| LDFI-style falsification | Closest systems competitor [R46] |
| Delta debugging | Strong, cheap, established [R65] |
| Anduril-style feedback ranking | Performance bar in systems [R49] |

### 2.7 Measurements that would establish improvement

1. `N_δ` and cost-to-threshold, with confidence intervals, at three budgets, over at least 20 tasks.
2. Win rate against each baseline, per task class, not pooled only.
3. Realised information: predicted EIG vs. observed reduction in posterior entropy (calibration).
4. Rank stability of the selector under prior perturbation [R29].
5. Total compute spent on selection, reported separately from experiment cost.
6. Where the selector loses, the task and the reason.

**[A]** A result that satisfies 1–3 and reports 5–6 honestly would be a real contribution even if
part 2 of H1′ is confirmed (loss at small budgets).

## 3. Final recommendations

### 3.1 Strongest research direction

**[A]** Budgeted experiment selection for *executable* engineering hypotheses, with a measured cost
model and decision-targeted information. Not autonomous discovery, not hypothesis generation, not a
universal schema. The evidence points here: the mechanism is mature (low risk), the domain is not
covered (a real gap), and the cost of testing is one laptop.

### 3.2 Most promising potential original contribution

**[A]** The join of two literatures that have not met: information-theoretic design [R36][R37][R38]
and systems experiment selection [R46][R48][R49], instantiated where hypotheses are executable and
cost is measured, with a reported boundary for when it fails (G1 + G5). Second candidate: the
falsification-versus-information comparison (G4), which is cheap and produces a clean statement.

### 3.3 First algorithm to investigate

**[A]** A decision-targeted EIG-per-cost selector with a submodular greedy pass, compared against
random, scripted and greedy-fix at three budgets. Simple enough to implement in a few hundred lines
and to explain in one page. Start with the BALD-style entropy difference as the estimator [R28],
because it is cheap; report its error against a nested Monte Carlo estimate [R26].

### 3.4 First benchmark to build later

**[A]** Not a large suite. 20–40 small tasks from one family (flaky-test diagnosis or agent-workflow
failure), each with a known cause, executable checks, a cost meter, a protected holdout, and a
required log of all attempts (G8, informed by [R83][R85][R87]). Build it after the selector exists,
so the tasks are not shaped by the method.

### 3.5 What to postpone or abandon

| Item | Decision | Reason |
| --- | --- | --- |
| Autonomous discovery engine | Postpone | Documented failure modes are unsolved [R19][R21] |
| LLM hypothesis generation | Postpone | Crowded and not the bottleneck [R13][R14] |
| Universal problem representation | **Abandon** | Evidence is against it [R70][R73][R76][R85] |
| Causal discovery on live telemetry | Postpone | Assumptions break in real systems [R52][R54][R58] |
| Rust core | Postpone | No measured bottleneck exists |
| Paper-writing automation | **Abandon** | Outside the mission; documented pitfalls [R11][R19] |
| Large benchmark suite | Postpone | Build one small, protected set first |

### 3.6 H1 decision

**Retain, revised as H1′ above.** The original text stays in the charter for the record, marked as
superseded, so the change is visible rather than silently edited.

## 4. Honest assessment of the project's prospects

**[A]** A meaningful contribution is realistic, but not the one the project was originally framed
around.

**Reasons for optimism**

- The gap is specific and documented: information-gain selection has not been applied to executable
  software hypotheses with a measured cost model.
- Strong baselines exist and are free [R46][R49][R65], which makes a fair comparison possible.
- The work fits a zero budget: small tasks, local models optional, existing benchmarks.
- Negative results are publishable here: the boundary where selection stops working [R42][R43][R44]
  is a useful contribution in an engineering setting.

**Reasons for caution**

- A reviewer will correctly say the objective is standard [R24][R26]. The contribution must be the
  instantiation, the cost model, the boundary measurement and the audit trail — not the formula.
- The strongest competitors are empirical systems with large engineering effort [R48][R49]. Beating
  them on their own tasks is unlikely; the fair claim is a different budget regime and a different
  question.
- Estimation cost can eat the savings [R26][R27]. This is the most likely way the project fails
  scientifically, and it should be measured first, not last.
- Without external contributors and peer review, the project can drift into impressive-looking
  documentation. The charter's claim rules are the only safeguard, and they must be enforced.

**Bottom line [A]:** the project can plausibly produce one honest, narrow, reproducible result within
a year of spare-time work. It is unlikely to produce an autonomous discovery engine. Planning for the
first and saying so about the second is the correct posture.

## 5. Unresolved questions

- **[unresolved]** Whether an EIG selector's estimation cost can be kept below the experiment cost it
  saves. No source found either way for software tasks.
- **[unresolved]** Whether hypothesis-set construction from code dominates selection quality (G7).
- **[unresolved]** Whether any published result measures experiments-to-solution as a primary metric
  for a discovery system. Not found in this review; this is a search limit.
- **[unresolved]** Whether the agent-failure taxonomies [R63][R64] cover causes that can be
  manipulated experimentally.
