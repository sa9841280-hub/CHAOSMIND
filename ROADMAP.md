# Roadmap

Phases are ordered by dependency, not by date. No phase has a promised completion date. A phase
starts only when the previous gate is met.

## Phase 0 — Foundation (current)

Repository structure, charter, architecture proposal, security and contribution rules.

**Gate:** documents reviewed for internal consistency; no unsupported claims; local clone
builds nothing yet and says so.

## Phase 1 — Prior art and problem framing

- Complete at least three prior-art reviews from [ORIGINALITY_REVIEW.md](ORIGINALITY_REVIEW.md).
- Choose one narrow software-engineering problem class with measurable outcomes (for example:
  flaky test diagnosis, or AI workflow output reliability under input perturbation).
- Define "reliable solution" and a cost model for that class.

**Gate:** a written review that says what is already known, plus a problem definition with
pre-defined success criteria.

## Phase 2 — Experiment substrate

- Evidence store: append-only run records with seeds, environment and artifacts.
- Sandboxed executor with explicit permissions and budgets.
- A reproducible runner: one command reruns an experiment and gets the same result.
- Two baseline selectors: random and scripted.

**Gate:** the same experiment reproduces on a second machine from the repository alone.

## Phase 3 — Selector and test of H1

- Pluggable information-guided selector.
- Pre-registered comparison against the baselines under equal budget.
- Results recorded whatever the outcome.

**Gate:** a measured comparison with confidence intervals, plus a written result. Negative
results are reported as results.

## Phase 4 — Analysis and knowledge

- Statistics with uncertainty and multiple-comparison control.
- Causal and counterfactual analysis over the evidence store.
- Knowledge base that carries findings between problems.

**Gate:** the system reuses a past finding to solve a new problem faster, and the improvement
is measured.

## Phase 5 — Second domain and extensibility

- A second domain module that needs no core changes.
- Model-backend swap demonstrated with two different backends, at least one local.
- Performance work, with Rust only where a measurement justifies it.

**Gate:** external contributor adds a domain module using documentation only.

## Known gaps to close early

- No license chosen yet. Needed before outside contributions can be accepted.
- No CI workflow yet. Add when the first executable code and tests exist.
- No packaging (no `pyproject.toml`) yet. Add in Phase 2.
- No contribution process tested with a real outside contributor.

## Explicitly out of scope for now

- Implementing the autonomous discovery engine.
- Paid services, hosted infrastructure or vendor lock-in.
- Large-scale benchmark suites before a single problem class reproduces.
