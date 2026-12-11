# Research Charter

This charter binds the project to honest method. It applies to everyone who writes research
material in this repository.

**Change log**

- 2026-12-11 — §2 revised after the Phase 0 prior-art review. The original H1 is kept below, marked
  as superseded, so the change is visible.

## 1. Scope

The project studies how to make engineering discovery systematic: how to choose experiments, how to
judge evidence, and how to carry knowledge forward. The first domain is software engineering and AI
workflow reliability. The long-term scope is general and domain-extensible.

## 2. Hypotheses

### 2.1 H1 (original, **superseded**)

> An information-guided experimental intelligence system can identify reliable engineering solutions
> with fewer experiments by selecting experiments according to expected information gain, execution
> cost and uncertainty.

**Why it was superseded.** The Phase 0 review found that the general form is contradicted by
published results. Active learning — the closest studied analogue — beat random sampling in about 61%
of cases in one careful study, and most methods fail to beat random at very small budgets. The
mechanism itself is established prior art, so the hypothesis was neither novel nor, as worded,
falsifiable. See [research/RESEARCH_FINDINGS.md](research/RESEARCH_FINDINGS.md) §2.

### 2.2 H1′ (current, **proposed, untested**)

> On software and AI-workflow reliability tasks that have a finite set of competing, executable
> explanations, a selector that ranks candidate experiments by expected information about the
> *decision* per unit of *measured* cost reaches a verified solution in fewer experiments than
> random, scripted-order and greedy-fix selection at medium budgets, and does not beat random at very
> small budgets.

**Status: proposed, untested.** Nothing in this repository currently supports or refutes it. The
second clause is a declared expected failure, not a hedge.

#### What would support H1′

On a pre-registered set of tasks, at matched budgets, `N_δ` (experiments until the posterior mass on
the true explanation exceeds `δ`, or until an accepted fix is found) is lower for the selector than
for each baseline, with confidence intervals that exclude zero, and the effect replicates on a
held-out task split. Realised information is calibrated: predicted expected information gain tracks
the observed reduction in posterior entropy.

#### What would refute H1′

No measurable advantage at any budget tested; or an advantage that vanishes when the selector gets a
flat or shuffled prior; or an advantage smaller than the compute spent on selecting; or an advantage
that exists only on tasks written by the same author after seeing the results.

#### Declared boundary

At very small budgets the selector is expected to lose to random, as documented for active learning.
Confirming that boundary is a result, not a failure.

#### Assumptions that must hold

1. The explanation set is finite and enumerable before the run.
2. A likelihood or simulator exists for the outcome given an explanation and an experiment.
3. Outcomes are stable enough that information is not noise-dominated.
4. Cost is measurable and varies enough across experiments to matter.
5. The acceptance criterion is fixed before the run and is not produced by the system under test.
6. Estimator error is small compared with differences between experiments.

#### Confounders to control

- Cost-model error between estimated and real execution cost.
- Unequal information available to different selectors.
- Overfitting to a single task family.
- Tuning the information-gain estimator after seeing the results.
- Flaky outcomes that make any selector look noisy.

## 3. Method rules

1. **Prior art first.** Before an experiment, write what is already known and link sources. See
   [ORIGINALITY_REVIEW.md](ORIGINALITY_REVIEW.md).
2. **Pre-registration.** Record the hypothesis, metrics, sample size, stopping rule and the
   definition of success in `research/` before running. Later changes are recorded as amendments
   with a reason.
3. **Reproducibility.** An experiment must state its environment, inputs, random seeds and the exact
   command to rerun it. Results without a rerun path are marked as unverified.
4. **Baselines.** Every claim compares against at least one honest baseline under the same budget.
   For this project the baseline set is fixed: random, scripted order, greedy-fix, cost-blind
   information gain, and at least one established systems method.
5. **Negative results are kept.** Failed hypotheses stay in the repository with a short explanation.
6. **Cost is a first-class metric.** Record effort, wall-clock time and any monetary cost, even when
   it is zero. Report the cost of selection separately from the cost of experiments.
7. **No invented sources.** Every citation must be one the author has opened. If you cannot verify
   it, say so or remove it.
8. **Log before prose.** Evidence is captured at run time. A claim that cannot be traced to a run
   record is labelled as unverified.

## 4. Claim discipline

- The project does not claim scientific novelty. A limited review was completed on 2026-12-11 and
  found the mechanism to be established prior art.
- Documents state the evidence level explicitly: `proposed`, `in progress`, `measured`,
  `reproduced` or `refuted`.
- Words such as "novel", "first", "state of the art" and "proves" are not used without a recorded
  review and measurement.
- Established results are cited as established, never re-derived as if new.
- Marketing language does not belong in research documents.

## 5. Data and ethics

- Experiments run on data the project may legally use. Prefer public benchmarks and synthetic data.
- No personal data is collected or committed.
- Any experiment that could cause harm outside a sandbox requires human approval and is documented
  as such.

## 6. Review

Research documents are reviewed for method, not for results. A reviewer checks that the hypothesis is
falsifiable, the metrics are defined before the run, the baselines are fair and the rerun path works.

## 7. Publication

Public results must be reproducible from this repository. If a result depends on a paid service or
private data, it is reported as a limitation, not as a project result.
