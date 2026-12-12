# CHAOSMIND

**Autonomous Engineering Discovery Infrastructure** — a programmable research system for
discovering, experimenting with and validating engineering solutions.

## Status

**Research prototype.** A working, tested benchmark exists in `src/chaosmind/`. It studies one
narrow question on synthetic tasks:

> When does information-guided experiment selection outperform logical falsification and
> simpler selection strategies under heterogeneous experiment costs, outcome noise and
> different budgets?

What exists: a deterministic task generator (48 tasks), six pre-registered selection policies plus
one exploratory policy, a follow-up `scripted_shuffled` baseline, an episode runner with an
enforced budget, metrics with bootstrap confidence intervals, a command-line interface, and 159
automated tests.

The follow-up baseline is a non-adaptive random permutation of the declared experiment order. It
is used only by the Phase 1.1 investigation and is never part of the pre-registered comparison.
That investigation found that the declared order itself was unusually good, because the generator
makes early experiments more informative. On the held-out split at the medium budget the declared
order beat a random permutation of itself by +0.213 BCCT (95% CI [+0.049, +0.438]). Against the
shuffled baseline the cost-aware selector still wins (+0.230, [0.050, +0.484]).

What does **not** exist: a general discovery engine, a language model, any experiment on real code,
and any evidence about real software debugging. The Phase 1 results are about the synthetic
environment only.

Phase 2 is a **feasibility study only**: a survey of public real-world failure benchmarks, a
proposed protocol on Defects4J, and an isolated environment for it. Real code was executed for the
first time on 2026-12-12: three development bugs, as an environment pilot, to check that the
harness works and to measure costs. That pilot is not a result about the research question.

Results: [research/PHASE_1_RESULTS.md](research/PHASE_1_RESULTS.md).
Design, fixed before the held-out run: [research/PHASE_1_BENCHMARK_SPEC.md](research/PHASE_1_BENCHMARK_SPEC.md).
Order-bias follow-up (exploratory): [research/PHASE_1_1_RESULTS.md](research/PHASE_1_1_RESULTS.md),
design in [research/PHASE_1_1_ORDER_BIAS_SPEC.md](research/PHASE_1_1_ORDER_BIAS_SPEC.md).
Real-world benchmark survey (no experiment run):
[research/PHASE_2_REAL_WORLD_BENCHMARK_SURVEY.md](research/PHASE_2_REAL_WORLD_BENCHMARK_SURVEY.md),
proposed protocol in [research/PHASE_2_EXPERIMENT_PROTOCOL.md](research/PHASE_2_EXPERIMENT_PROTOCOL.md),
isolation assessment in [research/PHASE_2_2_ISOLATION_ASSESSMENT.md](research/PHASE_2_2_ISOLATION_ASSESSMENT.md),
and the verified environment in
[research/PHASE_2_3_ENVIRONMENT_SETUP.md](research/PHASE_2_3_ENVIRONMENT_SETUP.md).
Phase 2.4 added a credential audit ([research/PHASE_2_4_SECURITY_AUDIT.md](research/PHASE_2_4_SECURITY_AUDIT.md)),
a static test-to-source reference map ([research/PHASE_2_4_REFERENCE_MAP_REPORT.md](research/PHASE_2_4_REFERENCE_MAP_REPORT.md))
and a development-only selector harness ([research/PHASE_2_4_SELECTOR_HARNESS_REPORT.md](research/PHASE_2_4_SELECTOR_HARNESS_REPORT.md)).
Phase 2.5 added diagnostic model validation, a runtime study, a frozen config and an
evaluation-readiness audit (decision: B — another development phase needed).
Phase 2.6 added failure analysis, an uncertainty-aware model with abstention,
mapping validation and a robustness suite (decision: B — more development needed).
Phase 2.9 implemented the minimal diagnostic evidence layer v2 prototype under
src/chaosmind/evidence_v2/ (10 adversarial tests pass).

## Quick start

```bash
export PYTHONPATH=src                       # Windows cmd: set PYTHONPATH=src
python -m unittest discover -s tests -t .   # 159 tests
python -m chaosmind list-tasks
python -m chaosmind run-task --task dev-balanced-00
python -m chaosmind run --splits dev --replicates 5
python -m chaosmind order-bias --splits dev --replicates 1   # exploratory follow-up
```

No GPU, no network, no API key, no paid service, Python 3.10 or newer. See
[docs/GETTING_STARTED.md](docs/GETTING_STARTED.md).

## Mission

Build a programmable, model-agnostic infrastructure that can:

1. understand complex engineering problems,
2. research possible approaches,
3. generate hypotheses,
4. design experiments,
5. execute controlled tests,
6. evaluate evidence,
7. progressively discover better solutions.

The system should combine large language models, classical algorithms, mathematical
optimization, specialized machine-learning models, experimentation engines, causal analysis,
counterfactual reasoning, reproducible scientific evaluation and extensible engineering
domain modules.

## First research hypothesis

> An information-guided experimental intelligence system can identify reliable engineering
> solutions with fewer experiments by selecting experiments according to expected information
> gain, execution cost and uncertainty.

The first application domain is **software engineering and AI workflow reliability**. The
long-term vision stays general-purpose and extensible. See [RESEARCH_CHARTER.md](RESEARCH_CHARTER.md).

## Engineering principles

- Modular architecture
- Model independence
- Reproducible experiments
- Evidence-based decisions
- Extensible plugin interfaces
- Local-first development
- Zero-cost development wherever possible
- Strict sandboxing and permissions
- Human approval for potentially destructive actions
- Comprehensive testing and documentation

Python is the initial core language. Rust is considered only when measured performance
requirements justify it. No paid APIs, paid cloud services or mandatory commercial
dependencies are introduced.

## Repository layout

| Path | Purpose |
| --- | --- |
| `research/` | Research notes, hypotheses, prior-art reviews, experiment protocols |
| `architecture/` | Architecture decisions and design documents |
| `experiments/` | Experiment definitions and their recorded results |
| `benchmarks/` | Benchmark definitions, datasets and harnesses |
| `docs/` | User and contributor documentation |
| `src/chaosmind/` | Core Python package: benchmark, policies, inference, evaluation, reporting |
| `tests/` | 161 automated tests (`unittest`, standard library only) |
| `examples/` | Reserved for runnable examples |
| `plugins/` | Domain and model plugins |
| `scripts/` | Local development and maintenance scripts |
| `.github/workflows/` | Continuous integration workflows |

## Documentation

**Using the prototype**

- [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md) — install-free setup and first commands
- [docs/BENCHMARK_GUIDE.md](docs/BENCHMARK_GUIDE.md) — task model, families, budgets, metrics
- [docs/ALGORITHM_DESIGN.md](docs/ALGORITHM_DESIGN.md) — the mathematics, its assumptions and its limits
- [docs/EXPERIMENT_REPRODUCTION.md](docs/EXPERIMENT_REPRODUCTION.md) — rerun a number and verify it

**Research**

- [research/PHASE_1_BENCHMARK_SPEC.md](research/PHASE_1_BENCHMARK_SPEC.md) — pre-registered design
- [research/PHASE_1_RESULTS.md](research/PHASE_1_RESULTS.md) — measured results and verdict
- [research/PHASE_1_1_RESULTS.md](research/PHASE_1_1_RESULTS.md) — order-bias follow-up (exploratory)
- [research/PHASE_1_1_ORDER_BIAS_SPEC.md](research/PHASE_1_1_ORDER_BIAS_SPEC.md) — follow-up design, fixed before the run
- [research/PHASE_2_REAL_WORLD_BENCHMARK_SURVEY.md](research/PHASE_2_REAL_WORLD_BENCHMARK_SURVEY.md) — survey of real-world failure benchmarks (no run)
- [research/PHASE_2_EXPERIMENT_PROTOCOL.md](research/PHASE_2_EXPERIMENT_PROTOCOL.md) — proposed real-world protocol, revised after audit, not run
- [research/PHASE_2_1_PROTOCOL_AUDIT.md](research/PHASE_2_1_PROTOCOL_AUDIT.md) — audit of the protocol against Defects4J v3.0.1
- [research/PHASE_2_1_PILOT_RESULTS.md](research/PHASE_2_1_PILOT_RESULTS.md) — pilot attempt, environment blocker, no test run
- [research/PHASE_2_2_ISOLATION_ASSESSMENT.md](research/PHASE_2_2_ISOLATION_ASSESSMENT.md) — isolation options, recommended WSL2 + Docker Engine, plan awaiting approval
- [research/RESEARCH_FINDINGS.md](research/RESEARCH_FINDINGS.md) — Phase 0 synthesis of prior art
- [research/prior_art/REFERENCES.md](research/prior_art/REFERENCES.md) — 95 verified references
- [research/prior_art/RESEARCH_GAPS.md](research/prior_art/RESEARCH_GAPS.md) — eight scored gaps

**Project**

- [VISION.md](VISION.md) — the long-term goal and its limits
- [RESEARCH_CHARTER.md](RESEARCH_CHARTER.md) — method, hypotheses and claim discipline
- [ARCHITECTURE.md](ARCHITECTURE.md) — proposed system layers and interfaces
- [ORIGINALITY_REVIEW.md](ORIGINALITY_REVIEW.md) — prior-art review record
- [ROADMAP.md](ROADMAP.md) — phased plan with gates
- [CONTRIBUTING.md](CONTRIBUTING.md) — how to contribute
- [SECURITY.md](SECURITY.md) — security model and reporting

## License

No license has been chosen yet. Until one is added, the default copyright rules apply and the
project is **not** open for reuse. This is a known gap, tracked in [ROADMAP.md](ROADMAP.md).

## Get involved

Read [CONTRIBUTING.md](CONTRIBUTING.md) first. The highest-value early contributions are
prior-art reviews and experiment protocols, not code.
