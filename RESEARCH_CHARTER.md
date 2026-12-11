# Research Charter

This charter binds the project to honest method. It applies to everyone who writes research
material in this repository.

## 1. Scope

The project studies how to make engineering discovery systematic: how to choose experiments,
how to judge evidence, and how to carry knowledge forward. The first domain is software
engineering and AI workflow reliability. The long-term scope is general and domain-extensible.

## 2. Working hypothesis H1

> An information-guided experimental intelligence system can identify reliable engineering
> solutions with fewer experiments by selecting experiments according to expected information
> gain, execution cost and uncertainty.

**Status: proposed, untested.** Nothing in this repository currently supports or refutes H1.

### What would support H1

On a fixed set of engineering problems, with a fixed budget of experiments, a selector that
scores candidate experiments by expected information gain per unit cost finds a reliable
solution in fewer experiments than:

- a random selector,
- a fixed scripted order of experiments,
- a greedy selector that only maximizes the immediate chance of a fix.

"Reliable" must be defined per problem before the run, for example: passes a specified test
suite, holds under a specified perturbation set, and meets a cost limit.

### What would refute H1

No measurable reduction in experiments, or a reduction that disappears when the selector is
given shuffled or uninformative priors. A refutation is a publishable result for this project.

### Confounders to control

- Cost model mismatch between the selector's estimate and real execution time.
- Unequal information available to each selector.
- Overfitting to a single problem set.
- Tuning the information-gain estimator after seeing the results.

## 3. Method rules

1. **Prior art first.** Before an experiment, write what is already known and link sources.
   See [ORIGINALITY_REVIEW.md](ORIGINALITY_REVIEW.md).
2. **Pre-registration.** Record the hypothesis, metrics, sample size, stopping rule and the
   definition of success in `research/` before running. Later changes are recorded as
   amendments with a reason.
3. **Reproducibility.** An experiment must state its environment, inputs, random seeds and
   the exact command to rerun it. Results without a rerun path are marked as unverified.
4. **Baselines.** Every claim compares against at least one honest baseline under the same
   budget.
5. **Negative results are kept.** Failed hypotheses stay in the repository with a short
   explanation.
6. **Cost is a first-class metric.** Record effort, wall-clock time and any monetary cost, even
   when it is zero.
7. **No invented sources.** Every citation must be one the author has opened. If you cannot
   verify it, say so or remove it.

## 4. Claim discipline

- The project does not claim scientific novelty until a prior-art review is complete and
  recorded in `research/`.
- Documents state the evidence level explicitly: `proposed`, `in progress`, `measured`,
  `reproduced` or `refuted`.
- Words such as "novel", "first", "state of the art" and "proves" are not used without a
  recorded review and measurement.
- Marketing language does not belong in research documents.

## 5. Data and ethics

- Experiments run on data the project may legally use. Prefer public benchmarks and synthetic
  data.
- No personal data is collected or committed.
- Any experiment that could cause harm outside a sandbox requires human approval and is
  documented as such.

## 6. Review

Research documents are reviewed for method, not for results. A reviewer checks that the
hypothesis is falsifiable, the metrics are defined before the run, the baselines are fair and
the rerun path works.

## 7. Publication

Public results must be reproducible from this repository. If a result depends on a paid
service or private data, it is reported as a limitation, not as a project result.
