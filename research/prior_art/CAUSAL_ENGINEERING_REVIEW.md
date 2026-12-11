# Area C — Causal Engineering Intelligence: Prior Art

**Reviewed:** 2026-12-11. **Scope:** causal discovery, causal inference, counterfactuals, automated
root-cause analysis (RCA), fault injection, failure propagation, distributed-system reliability,
AI-agent failure analysis, causal debugging. **Base:** [R46]–[R65].

Labels: **[E]** established · **[I]** implementation · **[A]** analysis · **[H]** hypothesis.

---

## 1. What is solved

**[E] Identification from a known graph is solved.** Do-calculus plus its completeness proofs settle
when an interventional distribution is estimable from observational data given a causal graph [R51].
This is closed theory. Do not re-derive it.

**[E] Counterfactual inference given a fully specified structural model is solved** by abduction,
action, prediction. CHAOSMIND may use this; it must not claim it.

**[E] Algorithms and tooling exist and are packaged.** PC/FCI and the TETRAD line [R52], continuous
structure learning with an acyclicity constraint [R53], and end-to-end libraries for
model→identify→estimate→refute (DoWhy) [R56][R57].

**[E] Within-program fault localisation is mature,** with spectrum-based methods and delta debugging
published and replicated over two decades [R65].

## 2. What is difficult

### 2.1 Assumptions that real systems break

- **[E]** Constraint-based discovery (PC, GES) is correct only asymptotically under faithfulness and
  no latent confounders [R52]. **[A]** Distributed systems violate both: metrics are aggregated,
  smoothed, sampled and mutually reactive, so the faithfulness assumption is not credible.
- **[E]** Continuous optimisation methods (NOTEARS) optimise a differentiable acyclicity penalty
  [R53]. **[E]** Subsequent work shows the first inner update largely determines the recovered
  structure, and the result is scale-sensitive and overfits [R55].
- **[E]** Benchmarks may be gameable: in generically sampled additive-noise models, marginal variance
  rises along causal order ("varsortability"), so methods score well on raw simulated data and fail
  after standardisation, where a trivial variance-sorting baseline matches them [R54].

**[A]** These are not implementation details. They mean causal discovery on production telemetry is
a research problem, and any CHAOSMIND claim of "causal analysis" must state which assumptions it
relies on and how it checks them.

### 2.2 The synthetic-to-real gap, measured

**[E]** A systematic study evaluated 9 discovery methods crossed with 21 RCA methods on 6 synthetic
and 4 real benchmark datasets and found that **no method stands out in all situations**, and that
performance on synthetic datasets may not reflect performance on real systems [R58]. Some methods
that lead on their own synthetic data do badly on other data [R58]. Methods degrade at scale: they
work on small metric sets and perform badly above roughly 200 metrics, and several exceeded a
one-hour budget or ran out of memory on larger graphs [R58].

## 3. Root-cause analysis in microservice systems

- **[I]** MicroRCA builds an attributed graph and ranks with personalised PageRank; validated on
  injected anomalies in a Kubernetes benchmark [R60].
- **[I]** MicroRank extends spectrum analysis to latency issues using trace data [R61].
- **[I]** CIRCA casts RCA as intervention recognition from observational data with causal inference
  [R59].
- **[I]** Eadro combines multi-source data (logs, traces, metrics) in one troubleshooting framework
  [R62].

**[A]** Three shared limits, all supported by [R58]:

1. Evaluation is almost entirely by **injected** faults, with a small number of simple fault types.
   Real incidents are compound, non-stationary and multi-root.
2. Most methods assume the **service call graph is the causal graph**. Interventions are rare.
3. The data volume is the binding constraint at scale [R58].

## 4. Fault injection and chaos engineering

**[E]** Chaos engineering is an established practice with a published method: define steady state,
hypothesise about failure, vary real-world events, and try to disprove the hypothesis [R50].

**The key result for CHAOSMIND is that experiment *selection* has been studied seriously in this
domain, with methods other than information gain:**

- **[I] LDFI / MOLLY** derives fault sets from the lineage of a successful outcome by SAT, so the
  injection is chosen to falsify the derivations that explain success. Reported: up to an order of
  magnitude fewer executions than random, and exponentially larger rule-outs on bug-free protocols
  [R46].
- **[I] LDFI-in-production** (FIT) adapts the method to a real architecture and documents the strain
  between the formal model and production reality [R47].
- **[I] Legolas** infers abstract states from code and uses a budgeted state round-robin policy over
  the injection space [R48].
- **[I] Anduril** ranks candidate faults using a static causal graph and feedback from each attempt;
  reproduced all 22 sampled real failures, median 8 minutes [R49].

**[A]** This is the most under-appreciated prior art for CHAOSMIND. The community already accepts
that *which* fault to inject is a search problem with a budget. It uses falsification, state
inference and feedback ranking — but not expected information gain over a probabilistic hypothesis
space, and it does not model heterogeneous execution cost explicitly. H1 is therefore a *replacement
of the selection rule*, not a new field.

## 5. AI-agent failure analysis

- **[E]** A taxonomy from 1,600+ annotated traces across 7 multi-agent frameworks gives 14 failure
  modes in 3 categories, with human inter-annotator agreement of 0.88 and an LLM judge at 0.77 [R63].
- **[E]** Trace-level localisation of agent errors is a separate, harder task: 148 human-annotated
  traces, 841 errors, 20 error types, traces averaging over 200k tokens, and current long-context
  models perform poorly [R64].

**[A]** This sub-area is **pre-benchmark**: taxonomies exist, but there is no established method for
choosing *which perturbation or test* would best discriminate between competing explanations of an
agent failure. Interventions are essentially absent; all analysis is observational trace analysis.
That is the clearest open space in Area C.

## 6. Localisation and debugging (the parts to reuse, not rebuild)

- **[E]** Delta debugging (`ddmin`) isolates a minimal failure-inducing input, and is deterministic
  and cheap [R65].
- **[A]** `ddmin` is itself an experiment-selection heuristic: it halves the search per step. It is a
  strong baseline for CHAOSMIND and should be treated as one, because beating it is not trivial.

## 7. Relevance matrix

| CHAOSMIND need | Existing capability | What is missing |
| --- | --- | --- |
| Representation of a failure explanation | Causal graphs [R52][R53], taxonomies [R63] | No shared, executable representation of "competing explanation" in software |
| Choosing which experiment to run | LDFI [R46], Legolas [R48], Anduril [R49], `ddmin` [R65] | Selection by information per unit cost; explicit cost model |
| Judging evidence | Do-calculus [R51], refutation in DoWhy [R57] | Audit of automated interpretation; see [R6][R19] |
| Agent-workflow reliability | Taxonomies [R63], trace localisation [R64] | Intervention design for agent failures |

## 8. Conclusion for Area C

**[A]** Causal *inference* is solved enough to depend on. Causal *discovery* on real telemetry is
not. Experiment *selection* in systems is established but uses non-information-theoretic signals.
Agent-failure analysis has no intervention design at all.

**[H]** The defensible contribution is narrow: apply a cost-aware, information-gain selection rule
to the choice of perturbation or diagnostic experiment in software and AI-workflow settings, and
measure it against LDFI-style falsification, `ddmin`, and random selection — with honest reporting
of where it loses.
