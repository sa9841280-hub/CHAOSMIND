# CHAOSMIND

**Autonomous Engineering Discovery Infrastructure** — a programmable research system for
discovering, experimenting with and validating engineering solutions.

## Status

**Design phase.** This repository currently contains planning documents only. There is no
working engine, and the project makes no scientific claims yet. See
[ORIGINALITY_REVIEW.md](ORIGINALITY_REVIEW.md) for the rules on claims.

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
| `src/chaosmind/` | Core Python package (not implemented yet) |
| `tests/` | Automated tests |
| `examples/` | Small runnable examples |
| `plugins/` | Domain and model plugins |
| `scripts/` | Local development and maintenance scripts |
| `.github/workflows/` | Continuous integration workflows |

## Documentation

- [VISION.md](VISION.md) — the long-term goal and its limits
- [RESEARCH_CHARTER.md](RESEARCH_CHARTER.md) — method, hypotheses and claim discipline
- [ARCHITECTURE.md](ARCHITECTURE.md) — system layers and interfaces
- [ORIGINALITY_REVIEW.md](ORIGINALITY_REVIEW.md) — prior-art process (not started)
- [ROADMAP.md](ROADMAP.md) — phased plan with gates
- [CONTRIBUTING.md](CONTRIBUTING.md) — how to contribute
- [SECURITY.md](SECURITY.md) — security model and reporting

## License

No license has been chosen yet. Until one is added, the default copyright rules apply and the
project is **not** open for reuse. This is a known gap, tracked in [ROADMAP.md](ROADMAP.md).

## Get involved

Read [CONTRIBUTING.md](CONTRIBUTING.md) first. The highest-value early contributions are
prior-art reviews and experiment protocols, not code.
