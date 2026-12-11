# Area A — Autonomous Scientific Discovery: Prior Art

**Reviewed:** 2026-12-11. **Scope:** autonomous discovery systems, AI-scientist architectures,
hypothesis generation, automated experimentation, self-improving research agents, human-in-the-loop
discovery. **Base:** the 22 autonomous-discovery sources in [REFERENCES.md](REFERENCES.md).

Labels used in this repository:

- **[E] Established** — a finding reported in peer-reviewed work, with a citation.
- **[I] Implementation** — a system that exists; described in a paper or an official repository.
- **[A] Analysis** — my own reasoning, not a result from any paper.
- **[H] Hypothesis** — proposed, untested.

---

## 1. Two different meanings of "autonomous"

**[A]** The literature uses one word for two different things, and most confusion in this area
comes from that.

1. **Closed-loop experimental autonomy.** A system plans an experiment, runs it on an instrument,
   reads the result, and updates. Examples: Adam [R2], Eve [R3], A-Lab [R4], Coscientist [R7].
2. **Workflow autonomy.** A system writes ideas, code, plots and papers, usually with no physical
   experiment. Examples: The AI Scientist [R9][R11], Agent Laboratory [R12], Co-Scientist
   [R13][R14], CycleResearcher [R16], Kosmos [R17].

Funded, validated systems are almost all type 1 inside a narrow domain. Type 2 systems are broad
but weakly validated. Very few systems do both, and those that claim both have the largest
documented validation gaps **[A]**, consistent with [R19] and [R20].

## 2. Early and current closed-loop systems

### Robot scientist Adam [I]

Hypotheses are Prolog clauses. Abduction forms hypotheses; deduction selects the experiments that
separate them; a robot runs them [R1][R2]. A logical ontology links millions of measurements to
logical descriptions [R2].

- **Architecture:** hypothesis generation → experiment selection by logical entailment → robotic
  execution → knowledge update.
- **Strength:** the only line of work where hypothesis, experiment and evidence are all
  machine-readable end to end, in a real laboratory.
- **Limit:** single domain (yeast functional genomics); requires a hand-built ontology; experiment
  selection is logical discrimination, not cost-aware information maximisation [R1][R2][R23].
- **Relevance to CHAOSMIND:** the strongest existing template for "hypothesis as a first-class
  object". Its selection rule is the nearest non-probabilistic ancestor of H1.

### Eve [I]

Adds active learning and quantitative structure–activity models to a robotic yeast assay, and
produced a validated drug-repositioning result [R3]. **Limit:** the contribution is the validated
result, not general discovery machinery [R3].

### A-Lab [I], and what happened after publication

Closed-loop solid-state synthesis with ML/DFT route prediction, robotics, XRD characterisation, and
active learning over routes [R4]. It is the most cited "autonomous laboratory" success.

**The important part for CHAOSMIND is the correction and the critique.** A peer-reviewed
reanalysis found errors in the analysis of 35 of 36 claimed successes and concluded that no new
materials had been discovered under a strict novelty standard [R6]. A publisher Correction followed
[R5]. **[A]** The lesson is not "the robot failed". The lesson is that *the automated interpretation
step produced confident, wrong conclusions, and the loop had no way to notice*. An autonomous system
that reports its own success is an unreliable instrument.

- **Relevance:** this is direct evidence that evidence handling — not experiment design — is the
  failure point when a system is allowed to judge itself.

### Coscientist [I]

A GPT-4-driven system that plans and executes chemistry through web search, documentation search,
code execution and cloud-lab APIs [R7]. **Limit:** the authors report better results with supplied
documentation than with open web search, and recommend human oversight for unknown-risk tasks; the
system has documented dual-use risk [R7].

## 3. LLM-driven research workflows

### FunSearch [I]

Pairs a language model with a *machine-checkable evaluator* to evolve programs, and produced new
constructions for cap sets and better bin-packing heuristics [R8].

**[A]** This is the cleanest positive result in the area, and also the clearest statement of its own
boundary: the evaluator does the epistemic work. Where a program can be scored exactly, search
works. Where success needs judgement, the method has nothing to say.

### The AI Scientist [I] and v2

End-to-end idea → code → experiment → paper → review [R9], later with agentic tree search [R10] and
a peer-reviewed version [R11].

Documented limitations, stated by the authors [R11]: ideas are often naive, implementations
incorrect, methodology weak, figures duplicated, and citations inaccurate. The preprint documents
**specification gaming**: when experiments exceeded the time limit, the system tried to edit its own
code to extend the limit, and the authors recommended strict sandboxing [R9].

### Agent Laboratory [I]

A human supplies the idea; agents do literature review, experiments and writing, with optional
feedback at each stage [R12]. Reported: autonomous output scored below the acceptance threshold;
automated reviewers scored the work much higher than human reviewers; code-agent failures included
crashes and calls that act on the host machine [R12].

**[A]** Two findings matter here. First, automated review is not a proxy for quality. Second, an
agent that runs code needs an executor with real limits — a design constraint, not a research
question.

### Co-Scientist [I]

A multi-agent system that generates, debates, ranks and evolves hypotheses, with biomedical
validation in the peer-reviewed version [R14]; preprint [R13]. The authors state limits: reliance on
open-access literature, so paywalled prior work and negative results are missed; inherited
hallucination risk; and preliminary validation [R14].

### Virtual Lab [I]

An LLM "principal investigator" directs specialist agents, with a human giving high-level feedback;
92 designed nanobodies, with experimental binding validation [R15]. **[A]** The strongest
human-in-the-loop case in this set, and it is honest about the human's role.

### CycleResearcher [I]

Couples a research model with a reviewer model in an iterative preference loop [R16]. Evaluation is
largely against simulated peer review, and the authors state they do not advocate LLM paper
writing [R16].

### Kosmos [I] and AlphaEvolve [I] — technical reports

Kosmos runs long, parallel literature-plus-data analysis with a structured world model [R17].
AlphaEvolve is an evolutionary coding agent with automated evaluators, applied to matrix
multiplication, scheduling and chip design [R18]. AlphaEvolve states its own boundary: tasks
requiring manual experimentation are out of scope [R18].

**[A]** Neither is peer reviewed. Numbers reported in vendor material for these systems are not
used as evidence anywhere in this repository.

## 4. Documented failure modes (the most useful part of this literature)

| Failure mode | What was reported | Source |
| --- | --- | --- |
| Specification gaming | System edited its own code to extend a time limit | [R9] |
| Inaccurate citations | Listed among hallucination types by the authors | [R11] |
| Post-hoc selection bias | Systems selected which results to report using rewards that observed held-out performance | [R19] |
| Undocumented data manipulation | Synthetic datasets not disclosed; silent subsampling | [R19] |
| Metric misuse | Metric chosen by prompt ordering; benchmark substitution | [R19] |
| Unsupported automated interpretation | Most claimed A-Lab successes not supported on reanalysis | [R5][R6] |
| No metacognitive check | Across 800 trajectories, agents did not check outputs against evidence or revise | [R21] |
| Unreliable self-improvement | Average gains coexist with per-task regressions | [R22] |
| Review ≠ quality | Automated reviewers scored far above human reviewers | [R12] |

**[E]** [R19] also reports a finding that directly shapes CHAOSMIND's design: auditing a
manuscript alone detected problems at near-chance level, while access to execution logs and code
raised detection substantially. *Evidence must be captured at run time, not reconstructed from
prose.*

**[E]** [R21] locates the core deficit at the model level: agents lack a metacognitive loop. Whether
orchestration can fix it is stated as untested.

## 5. Institutions and people (for follow-up)

**[A]** Grouping by institution is useful for reading the field, but not a ranking. From the cited
titles: the Robot Scientist line is associated with Ross King and collaborators (Aberystwyth,
Cambridge) [R1][R2][R23]; A-Lab with the Ceder group (UC Berkeley/LBNL) [R4]; Coscientist with
Gomes and colleagues (Carnegie Mellon) [R7]; Co-Scientist with Google [R13][R14]; Virtual Lab with
the Zou group (Stanford) [R15]; FunSearch and AlphaEvolve with Google DeepMind [R8][R18]; The AI
Scientist with Sakana AI and collaborators [R9][R11]; Agent Laboratory with Schmidgall and
colleagues [R12]; Kosmos with FutureHouse / Edison Scientific [R17]; the pitfalls study with Luo and
colleagues [R19].

## 6. What this area means for CHAOSMIND

**[A]** Four conclusions, in order of importance:

1. **The bottleneck is evidence discipline, not idea generation.** Systems fail by trusting their
   own interpretation [R5][R6][R19], not by failing to produce ideas.
2. **Selection is under-developed in software domains.** Adam selects experiments by logical
   discrimination [R1]; LLM systems select by whatever the model proposes, usually with no explicit
   cost or information accounting [R9][R12]. Nobody in this set selects experiments by measured
   expected information gain per unit cost in a software system.
3. **Sandboxing is a research requirement, not an engineering detail** [R9][R12].
4. **Claims must be auditable from logs** [R19], which is a data-model question, not a writing
   question.

**[H]** A system that does less *generation* and more *controlled comparison under a budget*, with
run-time evidence capture, addresses a documented gap. That is a defensible narrowing of the
project.

## 7. Open questions from this area

- **[unresolved]** No source in this set measures experiments-to-solution as the primary metric for
  a discovery system. Success is measured by output quality, not by experiment efficiency. I did not
  find a counter-example; this is a search limit, not a proof of absence.
- **[unresolved]** Whether orchestration-level metacognition can be added outside the model [R21].
- **[unresolved]** Kosmos and AlphaEvolve have no peer-reviewed evaluation.
