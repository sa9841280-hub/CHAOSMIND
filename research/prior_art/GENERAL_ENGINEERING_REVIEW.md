# Area D — General-Purpose Engineering Representation: Prior Art

**Reviewed:** 2026-12-11. **Scope:** whether a common computational representation exists for
engineering problems, constraints, objectives, hypotheses, experiments, observations, metrics and
evidence; whether one representation could span software, AI systems, security, databases,
optimisation and simulation. **Base:** [R66]–[R80], plus [R23][R76].

Labels: **[E]** established · **[I]** implementation · **[A]** analysis · **[H]** hypothesis.

---

## 1. Short answer

**[A]** No universal representation exists. What exists is a **thin, layered core** that has
converged, plus a set of thick, domain-bound schemas that have not. CHAOSMIND can build on the core.
It cannot honestly claim a universal representation, and should not try to build one.

## 2. The thin core that did converge

**[E] Rice's algorithm selection formulation** is the only schema that recurs unchanged across
fields: a problem space `P`, a feature space `F`, an algorithm space `A`, a performance measure `p`,
and a mapping from problem instances to algorithms [R66]. Its survey literature is mature [R67].

**[E] ASlib** succeeded as a shared format precisely because the community shared one objective and
one cost model (runtime to a cutoff) [R68]. **[A]** This is the single most useful data point in
Area D: a shared format emerged *where a shared measure existed*, not before it.

**[E] OpenML** represents three things — dataset, task (data + estimation procedure + measure), and
run — plus a flow description [R69]. **[A]** Note the gap: no hypothesis, no competing explanations,
no evidence judgement.

**[E] Provenance standards** give the only domain-independent description of *how a result was
produced*: entity, activity, agent, and derivation relations (W3C PROV-O, used inside RO-Crate)
[R76]. **[A]** PROV-O models *that* something was derived, not *whether it was justified*.

**[E] ML-ready dataset metadata** (Croissant) describes datasets and their structure [R70]. It does
not describe experiments or hypotheses.

## 3. The thick schemas, and how far each reaches

| Schema | Covers | Does not cover | Source |
| --- | --- | --- | --- |
| Rice / ASlib | instance, algorithm, scalar cost | hypotheses, evidence, why | [R66][R68] |
| OpenML | dataset, task, run | hypotheses, evidence judgement | [R69] |
| Croissant | dataset structure | experiments, hypotheses | [R70] |
| MLPerf | fixed workload + quality target | open problems (it fixes the problem space to make results comparable) | [R71][R72] |
| HELM | scenario × metric taxonomy | a single scalar; declares many metrics instead | [R73] |
| Evaluation harness | tasks + execution semantics | hypothesis, evidence | [R74] |
| BIG-bench | JSON task definitions (de facto) | formal schema | [R75] |
| RO-Crate / PROV | packaging + provenance | objectives, validity | [R76] |
| HPO / CASH | (dataset, loss, budget) as the problem | causal explanation, evidence | [R79][R80] |
| Robot scientist ontology | hypothesis as logical clause; experiment as logical description | any domain other than yeast genomics | [R1][R2][R23] |

**[E]** The Robot Scientist work is the only case where *hypothesis* and *experiment* are both
first-class machine-readable objects end to end [R1][R2][R23]. **[A]** It is also single-domain, and
its hypothesis language is a logic program, not a probabilistic model. It is a template, not a
transferable schema.

## 4. Why a thick universal schema fails — five mechanisms

1. **[E] Goodhart.** Optimising an imperfect proxy beyond a critical point decreases true-objective
   performance, and the simplest form of this cannot be avoided for an inexact metric [R77][R78].
   **[A]** A universal "success" field would immediately become a target.
2. **[E] Incommensurable objectives.** HELM exists because accuracy, calibration, robustness,
   fairness and efficiency are not reducible to one number [R73].
3. **[E] Cost is task-coupled and not portable.** Bayesian optimisation models evaluation cost as
   itself an uncertain, heterogeneous quantity [R26][R30]; MLPerf shows throughput and
   time-to-solution can move in opposite directions [R72]; RE-Bench makes the budget the comparison
   axis [R83]. **[A]** A single cross-domain cost scalar is a modelling error, not a simplification.
4. **[E] Execution semantics change the result.** Harness configuration — prompt format,
   normalisation, few-shot count — changes measured scores [R74]. **[A]** Therefore "the experiment"
   must include its executor configuration, or reproducibility is nominal.
5. **[E] Schema proliferation is observed.** Five agent benchmarks use mutually incompatible task
   formats; their own comparison table documents this [R85]. Datasets, experiments and provenance
   each have their own standard because no layer could absorb the others [R70][R76].

## 5. What is plausible, and what to adopt

**[A]** A defensible design is a tuple of thin facets with pluggable measures:

```
Problem  := <instance refs, feature/cost model, acceptance criteria, budget>
Hypothesis := <claim, scope, predicted observations, falsifier>
Experiment := <design refs, executor config, perturbations, cost estimate>
Run      := <experiment ref, environment, seeds, logs, artifacts, outcome>
Evidence := <run refs, metric vector with context, uncertainty, audit status>
Provenance := <derived-from graph over all of the above>
```

**[A]** Only three parts are genuinely portable: the run/provenance graph, the requirement that a
metric carries its own context, and the budget. Everything else must be supplied by a domain module.

**[E]** A relevant counterweight: a large meta-analysis of Kaggle competitions found little evidence
of substantial overfitting to holdout sets, while overtuning in HPO reanalyses is real but often
mild. **[A]** So the honest claim is "a shared measure is possible under institutional controls —
fixed workloads, hidden test sets, budget-matched comparison", not "metrics always collapse".

## 6. Verdict for Area D

- **[E]** No universal representation exists; the literature is layered for good reasons.
- **[A]** CHAOSMIND should adopt the thin core (Rice + provenance + budget) and refuse to define a
  universal objective or a universal cost scalar.
- **[A]** The defensible novelty is *not* a schema. It is an evidence record that carries audit
  status and pre-registration, which none of the surveyed formats carry [R69][R70][R76][R85].
- **[H]** A domain module can plug into the core without a core change. This is testable: build the
  core, then add a second domain and count the core changes. If the count is not zero, the
  representation claim fails.

## 7. Open questions

- **[unresolved]** No standard was found for representing *competing* hypotheses with a likelihood
  model outside causal graphical models [R52] and robotic-science logic [R2].
- **[unresolved]** Whether cost models transfer at all between software tasks. No source found that
  measures transfer of a learned cost model across engineering domains.
