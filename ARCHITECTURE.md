# Architecture

**Status: design plus partial implementation.** The experiment-selection benchmark,
the diagnostic evidence layer v2 prototype and the demonstrations are implemented.
This document still describes the intended overall shape. It is a proposal for the
not-yet-implemented parts.

## Principles that shape the design

- **Modular.** Each layer has a small interface and can be replaced.
- **Model-independent.** No layer may assume a specific language model or vendor.
- **Reproducible.** Every run records its inputs, configuration, seeds and environment.
- **Safe by default.** Execution happens in a sandbox with explicit permissions.
- **Local-first.** The default path needs no network and no paid service.

## Layers

```
 problem  ──►  representation  ──►  research / prior knowledge
                                        │
                                        ▼
                              hypothesis generation
                                        │
                                        ▼
                            experiment design + selection
                                        │
                                        ▼
                        execution (sandbox, permissions, budget)
                                        │
                                        ▼
                             evidence store (runs, artifacts)
                                        │
                                        ▼
                     analysis (statistics, causal, counterfactual)
                                        │
                                        ▼
                    knowledge base  ──►  next problem
```

### 1. Problem representation

A typed description of the problem: goal, constraints, acceptance criteria, known context,
available tools and cost limits. Domain modules provide the schema. Nothing in the core may
assume the problem is software.

### 2. Research and prior knowledge

Collects what is already known: repository content, documentation, experiment history and
literature supplied by the user. Retrieval is local by default. Sources are stored with their
origin so a claim can be traced.

### 3. Hypothesis generation

Produces competing, falsifiable hypotheses about causes and candidate fixes. Backends may be
language models, search over known fix patterns, or a human. Each hypothesis carries its
assumptions and its predicted observations.

### 4. Experiment design and selection

The research core of the project. Given competing hypotheses and a budget, propose
experiments and rank them by expected information gain against execution cost and
uncertainty. This layer is where hypothesis H1 is tested.

Required properties:

- Deterministic given a seed and the same inputs.
- Pluggable selection strategies (random, scripted, greedy, information-guided) so they can be
  compared under equal conditions.
- An explicit cost model, so a cheap, slow-to-inform experiment is not preferred by accident.

### 5. Execution

Runs experiments under a budget. Must provide:

- A sandbox with explicit filesystem, network and process permissions.
- A hard budget for time, steps and tokens.
- Full capture of inputs, outputs, logs and produced artifacts.
- Refusal plus a human-approval request for anything potentially destructive.

### 6. Evidence store

An append-only record of runs. Each run stores its configuration, environment, seeds, logs,
artifacts and outcome. Format is simple and inspectable (files plus an index) before any
database is considered.

### 7. Analysis

Statistics with uncertainty: effect sizes, confidence intervals, multiple-comparison control.
Causal analysis (graphs, interventions) and counterfactual reasoning build on the evidence
store. Analysis must not be able to rewrite evidence.

### 8. Knowledge base

Accumulated, checkable knowledge: which approaches worked, under which conditions, with which
evidence and confidence. Kept as plain files so it survives tooling changes.

### 9. Plugin interfaces

Three plugin kinds, each versioned and small:

- **Domain module** — problem schema, acceptance checks, cost model.
- **Model backend** — any hypothesis generator or evaluator behind one interface.
- **Experiment executor** — how a specific experiment type is run.

Plugins are loaded explicitly from a configured path. No plugin may grant itself permissions.

## Model abstraction

The core talks to capabilities, not vendors: `propose_hypotheses`, `score_experiment`,
`summarize_evidence`, `estimate_uncertainty`. A local model, a hosted model, a classical
heuristic or a human can implement each. The system must degrade gracefully when a capability
is unavailable.

## Data and formats

Prefer plain text and standard formats: JSON for structured records, JSONL for run logs,
Markdown for notes. Avoid proprietary formats in the critical path.

## Performance stance

Python first, for iteration speed and ecosystem. Rust is considered only when a measured
bottleneck justifies the added complexity, and only for a well-bounded component with a
documented interface.

## Open design questions

- How to represent a cost model that transfers between problem domains.
- How to estimate information gain when the hypothesis space is open-ended.
- How much of the loop can run without a language model, and what that baseline is worth.
- How to keep the evidence store small enough for a laptop over years of runs.

These questions are tracked in `research/`. Answers go in `architecture/` as decision records.
