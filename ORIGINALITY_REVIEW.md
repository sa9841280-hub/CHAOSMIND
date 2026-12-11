# Originality Review

**Status: limited review performed on 2026-12-11.** Scope and limits are stated in §3. The project
still claims **no** scientific novelty. The review shows that most of the intended mechanism is
established prior art.

## Rule

No document in this repository may use "novel", "first", "new state of the art" or "previously
unknown" about a project result unless this file contains a review that supports the claim, with
sources the reviewer opened.

## 1. When a review is required

- Before publishing a result outside the repository.
- Before writing a paper or a proposal.
- Before a README or site describes the approach as original.

Internal experiment notes may describe the approach plainly as "our current approach".

## 2. Outcome of the 2026-12-11 review

The review covered the four areas in `research/prior_art/`, with 95 sources checked against arXiv
and Crossref records. Full list: [research/prior_art/REFERENCES.md](research/prior_art/REFERENCES.md).
Synthesis: [research/RESEARCH_FINDINGS.md](research/RESEARCH_FINDINGS.md).

**Core conclusion: the central mechanism is established prior art.** Expected information gain,
Bayesian experimental design, cost-aware optimisation, submodular budgeted design, information-
directed sampling and bandits are all published, with proofs and standard baselines. The project
must treat them as prior art in every claim.

| Intended idea | Prior art status | Verdict |
| --- | --- | --- |
| Expected information gain as an experiment score | Established since 1956, with modern treatments | **Not original** |
| Choosing experiments by information per unit cost | Published as ratio, knapsack and decision-theoretic forms | **Not original** |
| Sequential and non-myopic design policies | Published, with documented pathologies of greedy selection | **Not original** |
| Submodular greedy design under a budget | Published with approximation guarantees for causal design | **Not original** |
| Selecting fault injections for efficiency | Implemented in several systems with different signals | **Not original** |
| Information-gain selection of *executable* software hypotheses with a measured cost model | No source found that does this | **Possibly open** |
| Boundary measurement: when information-guided selection loses to random in engineering tasks | Documented for active learning, not for engineering experiments | **Possibly open** |
| A universal representation of engineering problems | Evidence is against it; only a thin core converged | **Abandon** |
| Automating the whole discovery loop | Systems exist; documented failure modes unsolved | **Crowded and unproven** |

## 3. Limits of this review

Stated plainly, because they bound every claim the project can make:

- **Not a systematic review.** No exhaustive database queries with recorded protocols, no PRISMA
  screening, no complete citation snowballing.
- **Abstract-level reading in several cases.** Nature, PNAS, IEEE and ACM items were often read at
  abstract and preview level only. Numbers from those papers are not quoted in this repository.
- **Search is English-language and ML/systems-focused.** Adjacent fields (operations research
  practice, industrial DOE, reliability engineering) were sampled, not surveyed.
- **No full-text access to some books and paywalled papers.** Marked in the reference list.
- **No reproduction of any cited result.**

**Therefore:** absence of a hit is not proof of novelty. A later review may find prior art for the
"possibly open" rows. Until then those rows stay "possibly", never "new".

## 4. Review record

| Area | Reviewer | Date | Sources checked | Conclusion |
| --- | --- | --- | --- | --- |
| Autonomous discovery | CHAOSMIND Phase 0 | 2026-12-11 | 22 | Mature field; evidence handling is the weak point |
| Experiment selection | CHAOSMIND Phase 0 | 2026-12-11 | 22 (+4 systems) | Mechanism established; generic hypothesis contradicted |
| Causal engineering | CHAOSMIND Phase 0 | 2026-12-11 | 20 | Inference solved; discovery and intervention design open |
| General representation | CHAOSMIND Phase 0 | 2026-12-11 | 15 | No universal schema; thin core only |
| Benchmarks and evaluation | CHAOSMIND Phase 0 | 2026-12-11 | 15 | Cost and holdouts must be designed in |

## 5. How to contribute a review

1. Pick one area or one "possibly open" row.
2. Search at least three independent sources (arXiv, a publisher index, and a citation trail).
3. Read the primary sources. Do not cite anything you have not opened.
4. Write a short note in `research/` and add a row to §4.
5. State clearly whether the idea is covered, partly covered or open. Update §2 if a row changes.
