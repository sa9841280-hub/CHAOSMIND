# Originality Review

**Status: not performed.**

This document exists to stop the project from claiming novelty it has not earned. It defines
the review process and records its state. Until a review is recorded here, CHAOSMIND claims
**no** scientific novelty.

## Rule

No document in this repository may use the words "novel", "first", "new state of the art" or
"previously unknown" about a project result unless this file contains a completed review that
supports that claim, with sources the reviewer opened.

## When a review is required

- Before publishing a result outside the repository.
- Before writing a paper or a proposal.
- Before a README or site describes the approach as original.

A review is **not** required for internal experiment notes, which can describe the approach
plainly as "our current approach".

## Areas to review

The following areas are likely to contain related work. Each must be searched and summarized
before H1 is called original. The list is a starting point, not a complete survey:

- Design of experiments, sequential experimental design, response-surface methods.
- Bayesian experimental design and expected information gain.
- Active learning and Bayesian optimization, including cost-aware variants.
- AutoML and neural architecture search, as automated experiment-selection systems.
- Automated program repair, fault localization and test-based fix generation.
- Automated debugging and delta debugging.
- Causal discovery, intervention design and counterfactual inference.
- Agentic research loops and large-language-model-driven scientific discovery.
- Automated machine learning research systems and benchmark-driven agent evaluation.
- Meta-learning and transfer of search strategies across tasks.
- Reproducibility infrastructure and experiment tracking systems.

For each area, record: what it covers, how it relates to H1, what is already known, and what
would actually be different here.

## Review record

| Area | Reviewer | Date | Sources checked | Conclusion |
| --- | --- | --- | --- | --- |
| — | — | — | — | Not started |

## Expected honest outcome

Most of the components of H1 have prior work. The plausible contribution is the combination:
an engine that selects experiments by expected information gain per unit cost, inside a
reproducible, model-agnostic, sandboxed loop aimed at engineering problems, with measured
comparison against simple selectors. That is a narrower and more defensible claim than
"autonomous discovery". Expect the review to push the claim in that direction.

If the review shows the idea is already covered, the project records that and changes direction
or narrows its contribution. That is a normal and acceptable result.

## How to contribute a review

1. Copy the row template above.
2. Pick one area.
3. Find and read the primary sources. Do not cite anything you have not opened.
4. Write a short note in `research/` and link it from the row.
5. State clearly whether the idea is covered, partly covered or open.
