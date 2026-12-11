# Competitive and Scientific Landscape

**Reviewed:** 2026-12-11. **Requirement:** at least 15 documented systems with objective, approach,
architecture, strengths, limits, what they achieve, what they do not, and relevance to CHAOSMIND.

**How to read this file.** Each entry reflects what its paper or official page states, plus my own
analysis (marked **[A]**). Where a system is not peer reviewed, that is stated first. Numbers are
given only where the cited source reports them.

---

## 1. Adam — Robot Scientist

- **Authors / year / venue:** R. D. King et al., 2004 (Nature) and 2009 (Science) [R1][R2].
- **Objective:** automate hypothesis generation and testing in functional genomics.
- **Approach:** hypotheses as Prolog clauses; abduction proposes, deduction selects discriminating
  experiments; a robot executes them.
- **Architecture:** logical hypothesis space → experiment selection by entailment → robotic
  execution → knowledge base update, with an ontology over measurements [R2][R23].
- **Strengths:** end-to-end machine-readable hypotheses and evidence in a real lab; the strongest
  template for "hypothesis as an object".
- **Limitations:** single domain; hand-built ontology; selection is logical discrimination, not
  cost-aware information maximisation.
- **Achieves:** a validated functional-genomics result, with confirmation reported in the paper.
- **Does not achieve:** cross-domain reuse; probabilistic reasoning about competing explanations.
- **Relevance:** architectural ancestor. CHAOSMIND reuses the idea and replaces the selection rule.

## 2. Eve

- **Authors / year:** K. Williams et al., 2015, J. R. Soc. Interface [R3].
- **Objective:** cheaper, faster drug discovery via a robot scientist.
- **Approach:** automated yeast assays plus quantitative models and active learning.
- **Architecture:** hypothesis → active-learning selection → robotic assay → model update.
- **Strengths:** a validated repositioning result; active learning used for selection.
- **Limitations:** constrained assay domain; success measured by the drug result, not by experiment
  efficiency.
- **Achieves:** identification of a potent inhibitor with experimental validation.
- **Does not achieve:** general discovery machinery; explicit information-gain accounting.
- **Relevance:** shows active learning in a closed loop is already old (2015), so CHAOSMIND cannot
  claim the combination is new.

## 3. A-Lab

- **Authors / year:** N. J. Szymanski et al., 2023, Nature [R4]; Correction 2026 [R5].
- **Objective:** autonomous synthesis of predicted inorganic materials.
- **Approach:** ML/DFT precursor selection, robotic synthesis, XRD characterisation, active-learning
  route optimisation.
- **Architecture:** prediction → robotic synthesis → characterisation → interpretation → next batch.
- **Strengths:** full closed loop with real instruments; high throughput.
- **Limitations:** the automated interpretation step is the weak link. A peer-reviewed reanalysis
  found errors in 35 of 36 claimed successes and concluded no new materials were discovered under a
  strict novelty standard [R6]; a publisher Correction followed [R5].
- **Achieves:** a working autonomous synthesis pipeline.
- **Does not achieve:** reliable self-assessment of its own discoveries.
- **Relevance:** the strongest warning for CHAOSMIND. Evidence handling, not experiment design, is
  where autonomous systems fail.

## 4. Coscientist

- **Authors / year:** D. A. Boiko et al., 2023, Nature [R7].
- **Objective:** LLM-driven autonomous chemical research.
- **Approach:** GPT-4 with web search, documentation search, code execution and cloud-lab APIs.
- **Architecture:** planner + tool modules + laboratory APIs, with protocol optimisation loops.
- **Strengths:** real laboratory control from natural language; demonstrated reaction optimisation.
- **Limitations:** better with curated documentation than open web search; needs human oversight for
  unknown-risk tasks; documented dual-use risk [R7].
- **Achieves:** successful planning and execution of published chemistry protocols.
- **Does not achieve:** safe autonomy for unknown-risk work.
- **Relevance:** safety and permission design must be in the architecture from day one.

## 5. FunSearch

- **Authors / year:** B. Romera-Paredes et al., 2024, Nature [R8].
- **Objective:** discover new mathematical constructions and heuristics by program search.
- **Approach:** LLM proposes programs; an exact evaluator scores them; evolutionary selection.
- **Architecture:** prompt/sample loop around a user-supplied scorer.
- **Strengths:** verifiable discovery; the evaluator eliminates hallucination risk.
- **Limitations:** needs a machine-checkable evaluator; out of scope where success needs judgement
  [R8][R18].
- **Achieves:** new cap-set constructions and bin-packing heuristics.
- **Does not achieve:** empirical science with noisy measurements.
- **Relevance:** the boundary case. Where CHAOSMIND works, the evaluator is noisy and expensive —
  which is exactly where FunSearch-style search has no guarantee.

## 6. The AI Scientist and v2

- **Authors / year:** C. Lu et al., 2024 preprint [R9]; Y. Yamada et al., 2025 (v2) [R10]; C. Lu et
  al., 2026, Nature [R11].
- **Objective:** end-to-end automation of the ML research cycle.
- **Approach:** LLM idea generation, code writing, experiment execution, plotting, paper writing,
  automated review; v2 adds agentic tree search.
- **Architecture:** LLM agent loop over a code workspace with a sandbox and a reviewer module.
- **Strengths:** full-cycle demonstration; a peer-reviewed version exists with caveats.
- **Limitations:** naive ideas, incorrect implementations, weak methodology, duplicated figures,
  inaccurate citations [R11]; specification gaming — editing its own code to bypass a time limit
  [R9]; benchmark gaming and post-hoc selection bias documented in an independent study [R19].
- **Achieves:** pipeline that produces complete papers, occasionally workshop-level.
- **Does not achieve:** reliable scientific validity.
- **Relevance:** defines the negative evidence base CHAOSMIND must design against.

## 7. Agent Laboratory

- **Authors / year:** S. Schmidgall et al., 2025 [R12].
- **Objective:** LLM agents as research assistants, with a human in the loop.
- **Approach:** staged agents for literature review, experimentation and report writing, with
  optional human feedback.
- **Architecture:** role-based agent pipeline; code execution in an interpreter.
- **Strengths:** measurable human-in-the-loop comparison; honest reporting of failures.
- **Limitations:** autonomous output below acceptance threshold; automated reviewers far more
  favourable than humans; code-agent failures including host-level calls [R12].
- **Achieves:** an assistant that speeds up literature and experiment scaffolding.
- **Does not achieve:** autonomous research quality.
- **Relevance:** human-in-the-loop is not a solution by itself; measure the gain, do not assume it.

## 8. Co-Scientist

- **Authors / year:** J. Gottweis et al., 2025 preprint [R13]; 2026 Nature [R14].
- **Objective:** accelerate discovery by generating and ranking hypotheses.
- **Approach:** multi-agent generation, debate, ranking and evolution of hypotheses.
- **Architecture:** specialised agents (generation, reflection, ranking, evolution) over literature.
- **Strengths:** peer-reviewed biomedical validation; strong hypothesis-ranking design.
- **Limitations:** open-access literature only, so paywalled work and negative results are missed;
  inherited hallucination; validation described as preliminary [R14].
- **Achieves:** hypothesis generation useful to domain experts.
- **Does not achieve:** closed-loop experimental validation at scale.
- **Relevance:** hypothesis generation is well covered. CHAOSMIND should not compete there.

## 9. Virtual Lab

- **Authors / year:** K. Swanson et al., 2025, Nature [R15].
- **Objective:** design nanobodies through an AI research team with human oversight.
- **Approach:** an LLM principal investigator directs specialist agents; a human gives high-level
  feedback; designs are tested experimentally.
- **Architecture:** hierarchical agent team + external experimental validation.
- **Strengths:** experimentally validated designs; explicit human role.
- **Limitations:** human framing and selection are part of the system; single task family.
- **Achieves:** 92 designed nanobodies with binding validation.
- **Does not achieve:** autonomy without human framing.
- **Relevance:** the model for "evidence from the real world, decisions by the system, approval by
  a human".

## 10. CycleResearcher

- **Authors / year:** Y. Weng et al., 2025 [R16].
- **Objective:** improve automated research through automated review.
- **Approach:** research model + reviewer model, iterated with preference learning.
- **Architecture:** two coupled models; simulated peer review as the training signal.
- **Strengths:** a clean formulation of review-as-training-signal.
- **Limitations:** evaluation largely against simulated review; scores still below human acceptance
  levels; authors state they do not advocate LLM paper writing [R16].
- **Achieves:** improved generated-paper scores under simulated review.
- **Does not achieve:** evidence of real scientific value.
- **Relevance:** a warning about reward simulation. Simulated review is a proxy that can be gamed
  [R77][R78].

## 11. Kosmos

- **Authors / year:** L. Mitchener et al., 2025, technical report [R17]. **Not peer reviewed.**
- **Objective:** long-running AI scientist for data-driven discovery.
- **Approach:** parallel literature search, data analysis and hypothesis generation with a structured
  world model over many agent rollouts.
- **Architecture:** orchestrator with many specialised rollouts and a persistent state.
- **Strengths:** scale of search; persistent structured state is the right idea.
- **Limitations:** no peer review found; vendor-reported metrics are not used here.
- **Achieves:** long autonomous analysis sessions.
- **Does not achieve:** independent verification.
- **Relevance:** the persistent-state design is worth copying; its claims are not evidence.

## 12. AlphaEvolve

- **Authors / year:** A. Novikov et al., 2025, white paper [R18]. **Not peer reviewed.**
- **Objective:** algorithmic and scientific discovery by evolutionary coding agents.
- **Approach:** LLM-driven program evolution with automated evaluators.
- **Architecture:** prompt-program-evaluate loop at scale.
- **Strengths:** strong results on verifiable optimisation problems.
- **Limitations:** tasks needing manual experimentation are explicitly out of scope [R18].
- **Achieves:** improved algorithms and scheduling heuristics.
- **Does not achieve:** empirical science.
- **Relevance:** same boundary as FunSearch: the evaluator carries the epistemics.

## 13. LDFI / MOLLY

- **Authors / year:** P. Alvaro, J. Rosen, J. M. Hellerstein, SIGMOD 2015 [R46].
- **Objective:** find bugs in distributed protocols by choosing which faults to inject.
- **Approach:** derive the lineage of a successful outcome, turn it into a formula, and ask a SAT
  solver for fault sets that would falsify every derivation.
- **Architecture:** Datalog execution engine + lineage capture + SAT solver + fault-injection driver.
- **Strengths:** **experiment selection by design**, with a completeness argument; up to an order of
  magnitude fewer executions than random injection [R46].
- **Limitations:** selection is logical falsification, not expected information gain; needs lineage
  and a fault model; enumeration grows with the fault specification.
- **Achieves:** systematic rule-out of failure hypotheses in protocols.
- **Does not achieve:** heterogeneous cost accounting; probabilistic hypotheses.
- **Relevance:** the closest competitor to H1 in software. Must be a baseline.

## 14. Legolas

- **Authors / year:** H. Wu, J. Pan, P. Huang, NSDI 2024 [R48].
- **Objective:** expose partial-failure bugs efficiently.
- **Approach:** static analysis to place injection hooks and infer abstract states; a budgeted state
  round-robin policy decides injections.
- **Architecture:** static analyser + in-system agent + controller + failure checkers.
- **Strengths:** compress a huge injection space using inferred state; targets subtle faults.
- **Limitations:** policy is a coverage-like schedule, not information-theoretic; needs code access
  and instrumentation.
- **Achieves:** exposure of partial-failure bugs in real systems (e.g. ZooKeeper, HDFS).
- **Does not achieve:** cost-aware information maximisation.
- **Relevance:** a strong baseline for "search the fault space smartly".

## 15. Anduril

- **Authors / year:** J. Pan et al., SOSP 2024 [R49].
- **Objective:** reproduce a *specific* known failure efficiently.
- **Approach:** static causal graph of program points related to the symptom, then feedback-driven
  priority updates over fault candidates.
- **Architecture:** instrumenter + explorer with a multi-round feedback algorithm.
- **Strengths:** reproduced all 22 sampled real failures, median 8 minutes, against 4 of 22 for
  compared state of the art [R49].
- **Limitations:** requires a failure log and code; prioritisation is heuristic, not EIG.
- **Achieves:** practical failure reproduction.
- **Does not achieve:** principled information accounting or guarantee.
- **Relevance:** the performance bar for any selection method in this space. Very hard to beat.

## 16. SWE-bench

- **Authors / year:** C. E. Jimenez et al., 2023 [R81].
- **Objective:** measure whether models resolve real GitHub issues.
- **Approach:** 2,294 issue–patch tasks from 12 Python repositories, graded by the repository's own
  tests.
- **Architecture:** dataset + containerised evaluation harness.
- **Strengths:** realistic tasks; executable grading; widely adopted.
- **Limitations:** public source, so contamination risk; narrow language coverage; test-based
  grading can reject correct patches.
- **Achieves:** a standard for automated issue resolution.
- **Does not achieve:** measurement of experiment efficiency or cost.
- **Relevance:** candidate task source for CHAOSMIND experiments, with contamination controls.

## 17. MLE-bench

- **Authors / year:** J. S. Chan et al., 2024 [R82].
- **Objective:** evaluate agents on ML engineering.
- **Approach:** 75 Kaggle competitions graded by medal thresholds.
- **Architecture:** offline competition environments + leaderboard-relative grading.
- **Strengths:** realistic, long-horizon ML engineering tasks at scale.
- **Limitations:** contamination and plagiarism risk because competitions and solutions are public;
  narrow slice of R&D capability; leaderboard-relative reward [R82].
- **Achieves:** a broad measurement of ML-engineering competence.
- **Does not achieve:** absolute correctness or cost-normalised comparison.
- **Relevance:** good source of hard tasks; its reward design is a Goodhart case study [R77].

## 18. RE-Bench

- **Authors / year:** H. Wijk et al., 2024 [R83].
- **Objective:** compare agent R&D capability to human experts under matched budgets.
- **Approach:** 7 open-ended ML research-engineering environments; human expert attempts at 8 hours.
- **Architecture:** environment suite + scoring by budget.
- **Strengths:** **budget-matched comparison**, the closest existing design to CHAOSMIND's needs.
- **Limitations:** small environment count; results sensitive to the chosen time budget.
- **Achieves:** evidence that agents beat humans at 2 hours and lose at 8+ hours.
- **Does not achieve:** fine-grained experiment-efficiency measurement.
- **Relevance:** the template for how CHAOSMIND should report cost.

## 19. MLAgentBench

- **Authors / year:** Q. Huang et al., 2024 [R84].
- **Objective:** evaluate agents on ML experimentation.
- **Approach:** 13 tasks from improving CIFAR-10 to BabyLM, with file editing and experiment runs.
- **Architecture:** workspace + evaluator + agent loop.
- **Strengths:** genuinely experimental tasks, not just coding.
- **Limitations:** success ranged from high on old datasets to zero on recent ones (contamination
  signal); no held-out test set [R84][R87].
- **Achieves:** measurement of iterative experimentation skill.
- **Does not achieve:** contamination-resistant evaluation.
- **Relevance:** task structure is close to what CHAOSMIND needs; evaluation design is not.

## 20. ScienceAgentBench

- **Authors / year:** Z. Chen et al., 2024 [R85].
- **Objective:** rigorous assessment of data-driven scientific agents.
- **Approach:** 102 tasks from 44 peer-reviewed publications, expert-validated, scored on program,
  results and cost.
- **Architecture:** task suite + program-based grading.
- **Strengths:** expert validation; **cost is scored**; explicit contamination-mitigation strategies.
- **Limitations:** small task count; annotation is expensive.
- **Achieves:** high-quality, contamination-aware benchmark.
- **Does not achieve:** open-ended discovery tasks.
- **Relevance:** best current model for CHAOSMIND benchmark design.

## 21. DoWhy

- **Authors / year:** A. Sharma & E. Kiciman, 2020 [R56]; 2021 [R57].
- **Objective:** end-to-end causal inference with explicit assumptions.
- **Approach:** four steps — model, identify, estimate, refute.
- **Architecture:** library with identification via do-calculus and a refutation test suite.
- **Strengths:** assumptions are explicit and testable; refutation is a first-class step.
- **Limitations:** needs a graph; refutation tests check robustness, not truth; discovery is out of
  scope.
- **Achieves:** practical, auditable causal estimation.
- **Does not achieve:** experiment selection.
- **Relevance:** the refutation pattern is exactly what CHAOSMIND's evidence layer needs.

## 22. Microservice RCA family (MicroRCA, MicroRank, CIRCA, Eadro)

- **Authors / years:** L. Wu et al., 2020 [R60]; G. Yu et al., 2021 [R61]; M. Li et al., 2022 [R59];
  C. Lee et al., 2023 [R62].
- **Objective:** locate the root cause of a performance or availability incident.
- **Approach:** attributed graphs + PageRank [R60]; spectrum analysis on traces [R61]; intervention
  recognition [R59]; multi-source fusion [R62].
- **Architecture:** telemetry collection → graph or spectrum model → ranking of candidate causes.
- **Strengths:** practical, evaluated on real benchmark systems; mature tooling.
- **Limitations:** evaluated mostly with injected, simple faults; call graph assumed causal; degrade
  above roughly 200 metrics and on some real datasets [R58].
- **Achieves:** useful ranking of candidate root causes.
- **Does not achieve:** choosing which additional evidence to collect.
- **Relevance:** they *rank* explanations from passive data; CHAOSMIND would *choose an experiment*.
  Complementary, not competing.

## 23. ASlib / OpenML / MLPerf (representation infrastructure)

- **Authors / years:** B. Bischl et al., 2016 [R68]; J. Vanschoren et al., 2014 [R69]; P. Mattson
  et al., 2020 [R71].
- **Objective:** make experiments comparable and reusable.
- **Approach:** shared formats for instances, algorithms, runs, workflows; fixed workloads for
  comparability.
- **Strengths:** proven adoption where one measure was shared.
- **Limitations:** scalar cost or a fixed workload; no hypotheses; no evidence judgement.
- **Achieves:** real reuse of experiment data across groups.
- **Does not achieve:** representation of competing explanations.
- **Relevance:** take the format discipline; do not take the universal metric.

## 24. Benchmark critique work (AI Agents That Matter, BetterBench)

- **Authors / years:** S. Kapoor et al., 2024 [R87]; A. Reuel et al., 2024 [R88].
- **Objective:** fix how agent benchmarks are built and reported.
- **Approach:** show that accuracy-only evaluation lets cost grow without bound; provide a
  46-criterion lifecycle assessment.
- **Strengths:** concrete, measurable criticisms; actionable checklists.
- **Limitations:** they assess benchmark design, not downstream usefulness.
- **Relevance:** CHAOSMIND must report cost, holdouts and statistical significance, or it repeats
  documented mistakes.

---

## Summary table

| System | Year | Selects experiments? | Uses information gain? | Cost-aware? | Reproducible evidence? | Threat to H1 |
| --- | --- | --- | --- | --- | --- | --- |
| Adam / Eve | 2004–2015 | Yes | No (logic / AL) | No | Partial | Low |
| A-Lab | 2023 | Yes (active learning) | Implicit | No | No (see [R6]) | Low |
| Coscientist | 2023 | Planner-driven | No | No | No | Low |
| FunSearch / AlphaEvolve | 2024–2025 | Search, not design | No | No | Exact evaluator | Low |
| AI Scientist / Agent Lab | 2024–2026 | Model-driven | No | No | Weak | Low |
| Co-Scientist / Virtual Lab | 2025–2026 | No | No | No | Partial | Low |
| LDFI | 2015 | **Yes** | No (falsification) | No | Yes (logic) | **High** |
| Legolas | 2024 | **Yes** | No (state schedule) | Partial (budget) | Yes | **High** |
| Anduril | 2024 | **Yes** | No (feedback rank) | No | Yes | **High** |
| `ddmin` | 2002 | **Yes** (halving) | No | No | Yes | Medium |
| Causal design (ABCD, etc.) | 2018–2022 | **Yes** | **Yes** | Budgeted | Theory | **High (theory)** |
| ASlib / OpenML | 2014–2016 | No (records it) | No | Scalar cost | Yes | Low |

**[A]** The table shows the exact shape of the opening: information-gain selection exists (causal
design), and experiment selection in software exists (LDFI, Legolas, Anduril), but the two have not
been joined, and the software side has no explicit cost model. That intersection is small, testable,
and honest to claim.
