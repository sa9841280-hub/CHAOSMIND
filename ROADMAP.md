# Roadmap

Phases are ordered by dependency, not by date. No phase has a promised completion date. A phase
starts only when the previous gate is met.

## Phase 0 — Foundation (complete)

Repository structure, charter, architecture proposal, security and contribution rules.

**Gate:** documents reviewed for internal consistency; no unsupported claims; local clone
builds nothing yet and says so.

## Phase 0.5 — Prior art (complete, 2026-12-11)

Eight prior-art documents in `research/`, 95 machine-verified references, eight scored gaps, a
critical review of H1 that produced H1′.

**Gate:** met. Every citation was checked against the arXiv API or Crossref; two identifiers were
rejected as pointing to the wrong paper.

## Phase 1 — Prior art and problem framing

- Complete at least three prior-art reviews from [ORIGINALITY_REVIEW.md](ORIGINALITY_REVIEW.md).
- Choose one narrow software-engineering problem class with measurable outcomes (for example:
  flaky test diagnosis, or AI workflow output reliability under input perturbation).
- Define "reliable solution" and a cost model for that class.

**Gate:** a written review that says what is already known, plus a problem definition with
pre-defined success criteria.

## Phase 1b — First research prototype (complete, 2026-12-11)

A working, tested benchmark rather than a platform:

- Synthetic software-diagnosis environment: finite explanations, executable experiments, measured
  costs, configurable noise, seeds. 48 tasks (24 dev, 24 held-out) over 12 families.
- Six pre-registered selection policies plus one exploratory policy.
- Exact expected information gain, a validated sampling estimator, and a decision-targeted variant.
- Episode runner with an enforced budget, full traces and recorded selection overhead.
- Metrics with bootstrap confidence intervals, paired by task.
- CLI, four documentation pages, a pre-registered specification and a results document.
- 159 automated tests, standard library only, no network, no GPU.

**Result:** H1′ is **partially supported**. The cost-aware selector beats random
(+0.235 BCCT, 95% CI [+0.054, +0.482]) and greedy-fix at the medium budget on the held-out split,
and shows no advantage at the lowest budget as declared. It does **not** beat a fixed experiment
order. See [research/PHASE_1_RESULTS.md](research/PHASE_1_RESULTS.md).

**Gate:** met for a first controlled test. Not met for any claim about real software.

## Phase 1c — Order-bias follow-up (exploratory, complete, 2026-12-12)

A `scripted_shuffled` baseline (reproducible random permutation of the declared order) shows
that the Phase 1 `scripted` baseline was helped by the generator: at the medium budget on the
held-out split the declared order beat a random permutation of itself by +0.213 BCCT
(95% CI [+0.049, +0.438]). Against the shuffled baseline the cost-aware selector still wins
(+0.230, [+0.050, +0.484]). See [research/PHASE_1_1_RESULTS.md](research/PHASE_1_1_RESULTS.md).
This does not revise the Phase 1 confirmatory result.

## Phase 2a — Real-world benchmark feasibility (complete, 2026-12-12; survey only)

A survey of public benchmarks of real software failures, and a proposed experiment. No real bug has
been executed. Defects4J (`v3.0.1`, 854 active bugs) is the recommended first benchmark, on a
bounded four-project subset with one action type (run one test class).

- Survey: [research/PHASE_2_REAL_WORLD_BENCHMARK_SURVEY.md](research/PHASE_2_REAL_WORLD_BENCHMARK_SURVEY.md)
- Proposed protocol, not run: [research/PHASE_2_EXPERIMENT_PROTOCOL.md](research/PHASE_2_EXPERIMENT_PROTOCOL.md)
- Phase 2.1 audit and pilot attempt (2026-12-12): [research/PHASE_2_1_PROTOCOL_AUDIT.md](research/PHASE_2_1_PROTOCOL_AUDIT.md),
  [research/PHASE_2_1_PILOT_RESULTS.md](research/PHASE_2_1_PILOT_RESULTS.md). The audit found that
  `d4j test` cannot run a test class and that the framework does not fork a JVM per class, so the
  experiment unit was redesigned. The pilot did not run: this machine has no container runtime, no
  WSL and no administrator session.
- Isolation options assessed in
  [research/PHASE_2_2_ISOLATION_ASSESSMENT.md](research/PHASE_2_2_ISOLATION_ASSESSMENT.md): WSL2
  with Docker Engine inside it is the recommendation. Installation needs one administrator command
  and one reboot, and awaits explicit approval.

**Gate:** the environment part is met (Phase 2.3); the scientific part is not.

## Phase 2.3 — Verified research environment (complete, 2026-12-12)

WSL2 + Ubuntu 24.04 + Docker Engine, installed with one administrator approval and no reboot. A
pinned Defects4J `v3.0.1` image (`chaosmind/d4j:3.0.1`, digest `sha256:5fe8778f...`, 2.07 GB) runs
with no network, a read-only root filesystem, no host mount, no capabilities and resource limits.

- Pre-flight: 10 of 10 security checks pass, inside the container, repeated after a restart.
- Five-method validation gate of the class-level Ant target against `d4j test -t`: **pass, 5 of 5**.
- Three-bug development pilot (Lang-63, Lang-28, Time-5): 9 class runs, 8 valid, repeatable, and
  every trigger test fails on the buggy revision and passes on the fixed one.
- Measured: class run 0.48–1.25 s, compile 4.2–6.6 s, peak container memory 781 MB, peak work disk
  203 MB. Fixed overhead is **86–88 %** of a class run, which makes the equal-wall-clock track very
  likely uninformative (rule fixed in advance in Phase 2.1).

Harness in `benchmarks/phase2/`; record and limits in
[research/PHASE_2_3_ENVIRONMENT_SETUP.md](research/PHASE_2_3_ENVIRONMENT_SETUP.md); logs in
`experiments/phase2/phase2_3/`. No evaluation bug was touched and no experiment ran.

**Gate:** met for the environment. The next gate is the selector harness, the static reference map,
the leak checks and the frozen development-set costs, before any evaluation bug is touched.

## Phase 2.4 — Credential audit and development-only selector harness (complete, 2026-12-12)

Priority 0 credential audit: found one plaintext password file
(`/root/chaosres-credentials.txt`); rotated the `chaosres` password and securely
shredded the file; no exposure in Git, experiment logs or outside the local
machine. Record in [research/PHASE_2_4_SECURITY_AUDIT.md](research/PHASE_2_4_SECURITY_AUDIT.md).

Static test-to-source reference map on the three development bugs (Lang-63,
Lang-28, Time-5): coverage 0.929 / 0.885 / 0.923; 10 / 12 / 12 unmapped
(suites and fixtures); Time-5 trigger test maps to 14 candidates. Record in
[research/PHASE_2_4_REFERENCE_MAP_REPORT.md](research/PHASE_2_4_REFERENCE_MAP_REPORT.md).

Development-only selector harness with the five baselines (random, declared order,
greedy-fail, cost-blind EIG, cost-aware EIG): dev calibration shows the
information baselines beat random on Lang-63 and Lang-28, `eig_cost_blind`
fails on Lang-28 where `eig_cost_aware` succeeds, and Time-5 saturates (too easy
under the coarse likelihood model). Record in
[research/PHASE_2_4_SELECTOR_HARNESS_REPORT.md](research/PHASE_2_4_SELECTOR_HARNESS_REPORT.md).

Code: `src/chaosmind/realworld/`; tests: 161 pass.

**Gate:** met for the instrument. Evaluation remains on hold.

## Phase 2.9 — Diagnostic evidence layer v2 minimal prototype (complete, 2026-12-12)

Development-only. Implemented src/chaosmind/evidence_v2/ with static, dynamic,
and SBFL collectors, fusion, uncertainty/abstention, audit trail. 10 adversarial
tests pass. Decision: A (ready for bounded integration study).

## Phase 2.6 — Diagnostic model reliability and robustness (complete, 2026-12-12)

Development-only. Failure analysis, uncertainty-aware model with abstention,
mapping validation (Time-5: 9.63 candidates/test), robustness suite,
readiness decision B (more development required). Frozen config untouched;
candidate config hash fc3c9f74...

**Gate:** met for the audit. Evaluation remains on hold.

## Phase 2.5 — Diagnostic model validation and evaluation readiness (complete, 2026-12-12)

Development-only. Method-level reference map (coverage 0.986 / 0.885 / 0.961, but
coarse), adversarial validation (missing references and incomplete maps break the
selector), overhead investigation (retained at ~88-92%, isolation preserved),
frozen config (hash 0f848524...). Readiness audit decision: **B — another
development phase needed** (cost model based on 11 of 399 classes; method map
over-counts). Records: PHASE_2_5_DIAGNOSTIC_MODEL_VALIDATION.md,
PHASE_2_5_RUNTIME_STUDY.md, PHASE_2_5_EVALUATION_READINESS.md.

**Gate:** met for the audit. Evaluation remains on hold.

## Phase 2 — Experiment substrate

Partly delivered ahead of schedule by the Phase 1b prototype: the run records are append-only
per run id, carry seeds and an environment fingerprint, and the analysis cannot rewrite them.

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
- No CI workflow yet. Code and tests now exist, so the workflow can be added; it has not been.
- Packaging exists as a minimal `pyproject.toml`. It has not been published to any index and is
  not needed for local use (`PYTHONPATH=src` is enough).
- No contribution process tested with a real outside contributor.

## Explicitly out of scope for now

- Implementing the autonomous discovery engine.
- Paid services, hosted infrastructure or vendor lock-in.
- Large-scale benchmark suites before a single problem class reproduces.
