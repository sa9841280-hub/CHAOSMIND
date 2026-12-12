# Phase 2.8 — Diagnostic redesign survey

Development only. No evaluation access. No existing file modified.

## 1. Why the current model failed

The Phase 2.4-2.7 model used a name-based test-to-source map plus a fixed
likelihood (0.95 if the class is a candidate, 0.05 otherwise) and five
selector baselines. It failed on four measurable grounds:

1. Mapping precision is unknown; coverage (0.885-0.929) is not accuracy.
2. Candidate explosion on Time-5 (9.63 candidates per test) from method-name
   matching without receiver-type awareness.
3. Wrong references cannot be detected (2/5 adversarial cases flagged).
4. The cost model rests on 11 of 399 measured classes.

The failure is in the evidence layer, not the selector. The selector is sound
given reliable evidence. The replacement target is therefore the evidence layer.

## 2. Alternative diagnostic representations

### A. Static dependency and call-graph analysis
Build a call graph from source (AST or bytecode) and map each test to the
classes/methods it can reach. Receiver types are known, so a call `x.get()`
resolves to the declared type of `x`, not every class with `get`.
- Evidence quality: high if the graph is complete.
- Mapping precision: better than name matching; still misses reflection,
  dynamic dispatch, and generated code.
- Cost: moderate; one parse per project.
- Scalability: good for Java.
- References: Tip et al. (1995) call-graph construction; Soot/Doop.

### B. Dynamic test coverage and execution traces
Run each test under a coverage tool (JaCoCo/Cobertura) and record which
classes and methods execute. This gives ground-truth exercise sets.
- Evidence quality: highest (observed behaviour).
- Mapping precision: high; but only tests that are runnable and that pass/fail
  cleanly produce traces.
- Cost: high (one run per test class); exactly the cost already measured.
- Scalability: limited by runtime.
- References: Jones et al. (2002) Tarantula; Abreu et al. (2007) Ochiai.

### C. Spectrum-based fault localization (SBFL)
Rank components by how often they appear in failing vs. passing tests
(Tarantula, Ochiai, DStar). Needs a failing test and passing tests.
- Evidence quality: medium; needs both outcomes.
- Mapping precision: indirect (components, not tests).
- Uncertainty: SBFL scores are not calibrated probabilities.
- References: Jones & Harrold (2005); Abreu et al. (2009).

### D. Program slicing and data-flow analysis
Backward slice from the failure point; components in the slice are suspects.
- Evidence quality: high for a single failure; expensive.
- Scalability: poor on large codebases.
- References: Weiser (1981); Agrawal & Horgan (1990).

### E. Hybrid static and dynamic evidence
Combine call-graph (static) with coverage (dynamic). Static gives reachability;
dynamic gives actual execution. Disagreement is itself a signal.
- Evidence quality: highest potential.
- Uncertainty representation: natural (agreement/disagreement).
- Cost: high.
- This is the recommended direction.

### F. Probabilistic graphical representations
Represent test-to-component relationships as a bipartite graph or Bayesian
network with explicit uncertainty nodes. Supports multiple causes and
contradictory evidence.
- Evidence quality: depends on inputs.
- Uncertainty representation: explicit and first-class.
- Cost: moderate.
- References: Pearl (1988); Koller & Friedman (2009).

### G. Other credible approaches
- Mutation-based fault localization (Metallaxis): mutate components, check
  which mutations change test outcomes. High precision, very high cost.
- Information-retrieval (IR) fault localization: match bug reports to code.
  Not applicable (no bug reports here).
- Delta debugging / change impact: compare buggy vs. fixed revisions. Uses
  patches, so it is evaluation leakage here; forbidden.

## 3. Established vs. proposed

Established research: A, B, C, D, F, and mutation-based (G). Proposed by us:
the hybrid E combining type-aware static call graphs with dynamic coverage,
plus an explicit uncertainty node layer. The hybrid is a design proposal, not
an established method.

## 4. Comparison summary

| Approach | Evidence quality | Mapping precision | Detects wrong refs | Uncertainty | Cost | Scalability |
| --- | --- | --- | --- | --- | --- | --- |
| A static call graph | medium-high | medium-high | no (needs ground truth) | low | medium | high |
| B dynamic coverage | high | high | partial (absence of trace) | medium | high | medium |
| C SBFL | medium | low-medium | no | low | low | high |
| D slicing | high (single fault) | high | no | low | very high | low |
| E hybrid | highest | highest | partial | high | very high | medium |
| F probabilistic graph | depends on inputs | depends on inputs | yes (via contradiction) | high | medium | medium |
| Mutation | highest | highest | partial | medium | extreme | low |

No single approach dominates. The hybrid (E) plus a probabilistic uncertainty
layer (F) is the only combination that addresses both precision and
uncertainty, at the cost of runtime.

## 5. Recommendation

Do not implement the complete replacement yet. First build a small prototype
of the hybrid evidence layer (type-aware static call graph + dynamic coverage
on one development bug) and measure mapping precision against the coverage
ground truth. If precision is not materially better than the name-based map,
revisit the design before any evaluation step.
