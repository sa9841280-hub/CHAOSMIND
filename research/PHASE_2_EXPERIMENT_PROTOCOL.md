# Phase 2 — Proposed experiment protocol (revised after audit, not run)

Status: **proposal, revised 2026-12-12 after the Phase 2.1 audit. Nothing in this document has been
executed.** The audit that produced the changes is
[PHASE_2_1_PROTOCOL_AUDIT.md](PHASE_2_1_PROTOCOL_AUDIT.md). The pilot record is
[PHASE_2_1_PILOT_RESULTS.md](PHASE_2_1_PILOT_RESULTS.md). The survey is
[PHASE_2_REAL_WORLD_BENCHMARK_SURVEY.md](PHASE_2_REAL_WORLD_BENCHMARK_SURVEY.md).

This protocol is exploratory. It does not revise Phase 1 or Phase 1.1, and its results must be kept
in a separate directory and reported separately.

## 0. Changes since the first draft

| Change | Why |
| --- | --- |
| Experiment unit: one test class through a pinned auxiliary Ant target, with a method-level fallback | `d4j test` cannot run a class, and the framework's JUnit task does not fork a JVM per class |
| "Fresh JVM" replaced by "one process per experiment" | JUnit runs inside the Ant JVM (`fork="no"`) |
| Budget split into Track A (equal count) and Track B (equal time) | The first draft divided by cost while counting experiments |
| Evaluation selection stratified by project, quota 16 Math + 8 Chart | One combined list could starve Chart |
| Likelihood model kept, with six development-only checks and a stated ceiling | Class-name matching has known failure modes |
| Invalid experiments defined and recorded | An empty failure file is not a pass; the exit code is 0 on test failure |

---

## 1. Research question

> On real Java defects, under a fixed budget, does cost-aware information-guided selection of test
> classes identify the faulty class more often than random, declared-order, or greedy selection?

This is the Phase 1 question moved from a synthetic task generator to real bug-fix commits.

## 2. Hypotheses

- **H2a (primary).** At the medium budget, `eig_cost_aware` has higher top-1 fault-localisation
  accuracy than `random` on bugs it was not designed on (Track A).
- **H2b (secondary).** The same holds against a declared (alphabetic) class order, and against a
  greedy baseline that always picks the class most likely to fail under the current MAP hypothesis.
- **H2c (secondary).** At the lowest budget the advantage is absent or smaller. This direction is
  declared again so that a large low-budget result is not over-read.
- **H2d (conditional, Track B only).** Under equal wall-clock budgets, `eig_cost_aware` finds the
  faulty class more often than `random`. This is tested **only** if the pilot shows fixed overhead
  below half of the median experiment cost. Otherwise it is reported as untested.

There is no hypothesis about fixing code. No action model exists for real projects, so `greedy_fix`
is not carried over.

## 3. Benchmark

**Defects4J, tag `v3.0.1`, commit `6d54320e0db5a357f9ab38a8e4d2e5aead7e1c09`.** 854 active bugs over
17 projects; 10 deprecated bugs are excluded by the benchmark and are not used.

### 3.1 Projects and quotas

| Split | Project | Active bugs | Quota |
| --- | --- | ---: | ---: |
| Development | `Lang` | 61 | 10 |
| Development | `Time` | 26 | 6 |
| Evaluation | `Math` | 106 | 16 |
| Evaluation | `Chart` | 26 | 8 |

Counts are from each project's `active-bugs.csv` at the pinned tag. Development is used to build and
debug the harness, to measure costs, and to calibrate the model. Evaluation is used once.

### 3.2 Selection rule (fixed before any run)

Per project, independently:

1. Read `active-bugs.csv`.
2. Rank bugs by `sha256("20261212|<project>|<bug_id>")`, ascending.
3. Walk the ranking. Keep a bug if the reproduction gate passes: the trigger tests fail on `<id>b`
   and pass on `<id>f` in the pinned container.
4. Stop at the quota.
5. Write `bugs.csv` (kept) and `exclusions.csv` (rejected, with reason) and report the final count per
   project.

Rules:

- A project never borrows quota from another. A shortfall is reported and lowers that project's
  quota only.
- The gate uses the answer key, but it is applied identically to every policy and before any policy
  runs. This is inclusion by reproducibility, not by outcome.
- No evaluation bug is inspected by hand or removed after the first episode.
- Provisional pre-gate lists are in the pilot document; they become final only after the gate.

### 3.3 Exclusions

Bugs that fail the reproduction gate, bugs with a compile error in the pinned image, and deprecated
bugs. Nothing else.

## 4. What an experiment is

**One experiment = run one test class, once, in one container process, on the buggy revision, and
observe which of its test methods passed and which failed.**

### 4.1 How the class is executed

The framework's CLI cannot do this (audit §2). The class is executed by a pinned auxiliary Ant
target in this repository:

```bash
ant -f benchmarks/phase2/ant/run-entry.xml \
    -Dd4j.home=/opt/defects4j \
    -Dtest.entry.class=org.apache.commons.lang3.math.NumberUtilsTest \
    -DOUTFILE=/results/failing_tests \
    -DALLTESTS=/results/all_tests \
    run.entry.class
```

The target imports the framework's `defects4j.build.xml`, depends on `compile.tests`, and runs
`<junit fork="no">` with the framework's classpath, instrumented classes and formatter, but with
`<test name="${test.entry.class}"/>` and no `methods` attribute, so every method in the class runs.

**Validation gate.** On five development methods, this target must produce the same failure list as
`d4j test -t Class::method`. If it does not, the protocol falls back to the method unit (§4.3) and the
reason is recorded.

### 4.2 What the measurement includes

- Ant start, JVM start, the compile up-to-date check (`compile.tests`) and the test-file scan
  (`update.all.tests`). This fixed overhead is charged to every experiment and reported as a share
  of total time.
- Execution of every method in the class.

### 4.3 Fallback unit

If the validation gate fails: one experiment = one test method, run by `d4j test -t Class::method`.
This is fully supported and gives a fresh process per experiment. Its cost is dominated by fixed
overhead, so Track B is dropped, H2d is reported as untested, and the report says that the cost arm
of the study could not be tested on this benchmark. No silent substitution is allowed: the unit used
is stated in the manifest and in every table.

### 4.4 Outcome extraction

- `all_tests` lists every executed test. `failing_tests` lists failures with a stack trace.
- An experiment is **valid** only if at least one method of the class appears in `all_tests`.
  Otherwise it is recorded as `invalid`, consumes its budget, and does not update the posterior.
- The exit code is ignored: `d4j test` returns 0 when tests fail.

### 4.5 Not experiments

Inspecting a log, collecting coverage, editing code, adding probes, re-running a test to confirm a
fix, and reading the issue report are **not** experiments in this protocol. They have different
costs and different information content, and this study cannot model that difference honestly.

## 5. Budgets

### 5.1 Track A — equal experiment count

- All policies run exactly N classes, N ∈ {4, 10}.
- Every policy pays the same fixed overhead per experiment.
- `eig_cost_aware` maximises EIG per predicted second, but the budget is not time. **Under Track A
  it optimises information per second of work, not total time spent.** It gains nothing from being
  cheap, and it can lose if cheap classes are uninformative. The report states this.
- Runtime is reported beside accuracy, not used to stop.

### 5.2 Track B — equal wall-clock

- All policies receive the same budget in seconds of experiment execution.
- Budgets are set at freeze time from development costs only: `T_low = 10 × median dev class cost`
  and `T_high = 40 × median dev class cost`. The values are written into the manifest before the
  evaluation run.
- Cost priors: median wall-clock per class, per project, measured on development bugs in the same
  container. Missing class → project median. Count of fallbacks is reported.
- Selection is by predicted cost. The harness enforces the budget with actual elapsed time.
- An experiment whose predicted cost exceeds the remaining budget is skipped. If none is affordable,
  the episode stops. If an experiment overruns, it finishes and is charged at its actual time; the
  episode then stops.
- Evaluation runtimes never feed back into selection. Any overrun is counted and reported.
- Track B is analysed only if pilot overhead is below 50% of the median experiment cost. Otherwise
  H2d is untested and no cost-aware claim is made under equal time.

## 6. Hypothesis space and observation model

Fixed before the run; changed only on development data, and any change is committed before the
evaluation run.

- **Hypotheses**: one per top-level source class in `dir.src.classes`. Inner classes fold into the
  outer class. Hundreds of hypotheses per project.
- **Prior**: uniform. No static or issue-text prior.
- **Reference map**: for each test class, the set of project classes named in its source after
  resolving imports and same-package names. Nested references fold to the outer class. Reflection
  contributes only an exact fully qualified string match. Ambiguous simple names are treated as
  references to all candidates.
- **Likelihood**: `P(fail | c, T) = 0.6` if `c` is in `refs(T)`, else `0.05`. Fixed a priori, not
  tuned on evaluation.
- **Update**: Bayes over pass/fail per method, then per class (the class fails if any method fails).
- **EIG**: exact expected entropy reduction over the two outcomes.
- **Stop**: budget spent, or MAP posterior ≥ 0.9.

### 6.1 Development-only checks

| Check | Output |
| --- | --- |
| Reference-map coverage | Share of test classes with an empty map, median and 90th percentile map size |
| Import handling | Count of wildcard imports and unresolved simple names |
| Nested classes | Count of folded `$` entries |
| Ambiguity | Count of simple names that resolve to more than one class |
| Reflection | Count of string-literal class references |
| Calibration | Brier score and decile reliability table on development bugs |
| Ceiling | Same selector with a coverage-derived map on development bugs; the gap is the price of the static approximation |

No evaluation outcome enters any of these.

## 7. Policies

| Name | Rule | Uses cost | Uses information |
| --- | --- | --- | --- |
| `random` | Uniform over unrun classes | no | no |
| `declared_order` | Alphabetical by FQCN, first unrun | no | no |
| `greedy_fail` | argmax Σ p(h)·P(fail \| h, T) | no | no (exploitation) |
| `eig_cost_blind` | argmax EIG | no | yes |
| `eig_cost_aware` | argmax EIG / predicted cost | yes | yes |

`declared_order` is not assumed neutral. Phase 1.1 showed what a helpful order can do, so the report
gives the rank correlation between alphabetic position and measured cost.

**External reference, not an equal-budget competitor**: Ochiai spectrum-based localisation over the
full suite. It is reported at its own, much higher cost. It is never described as a win or loss at
equal cost.

## 8. Metrics

Primary:

- **Top-1 fault-localisation accuracy**: MAP class after the budget is in `classes.modified`.

Secondary:

- Top-5 accuracy and mean reciprocal rank of the first correct class.
- Experiments to the first failing test (censored at the budget).
- Cost spent, in experiments and in seconds; fixed-overhead share.
- Selection overhead (seconds inside `select`).
- Calibration of the chosen experiment's predicted failure probability.
- **Resolved**: top-1 correct and the trigger test executed.
- Per-project descriptive tables. No project-level interval is used to claim an effect.

## 9. Design and sample size

| Factor | Levels |
| --- | --- |
| Policy | 5 |
| Budget (Track A) | 4, 10 classes |
| Budget (Track B) | `T_low`, `T_high` from dev |
| Replicates | 5 (policy randomness; the paired unit is the bug) |
| Evaluation bugs | 24 (16 Math, 8 Chart) |
| Development bugs | 16 (10 Lang, 6 Time) |

Evaluation episodes: 5 policies × 2 budgets × 5 replicates × 24 bugs = **1,200** per track. At most
10 classes per episode, so at most 12,000 class executions per track, plus 24 full-suite runs for
Ochiai.

Sizing rule, fixed in advance: if the pilot's median class runtime exceeds 5 s, replicates drop to 3
and the change is recorded in the manifest. Bugs are never dropped to fit the schedule.

## 10. Reproducibility procedure

1. Build one image from a pinned `Dockerfile`: Debian base by digest, JDK 11, Ant, Git, SVN, Perl,
   `cpanm`, Defects4J at `v3.0.1`. Dependency caches are populated during the build, when network is
   allowed once.
2. Run with `--network none`, `--read-only`, a `tmpfs` work directory, and CPU/memory limits.
3. Pre-flight: `defects4j info -p P` and one development bug's trigger test must behave as recorded.
   If not, stop.
4. Freeze `bugs.csv`, `costs.csv`, `likelihood.json` and `protocol.sha256` before the first
   evaluation episode.
5. Run: `python -m chaosmind.realworld run --manifest bugs.csv --policies ... --budgets 4,10 --replicates 5 --out experiments/phase2/run-<date>`.
   This command does not exist yet; it is the deliverable of a later phase.
6. Artifacts: `manifest.json` (image digest, tag, commit, seeds, timezone, machine, versions),
   `runs.csv` (one row per episode, with the executed order and validity flag), `outcomes.csv`,
   `analysis.json`, `report.md`.
7. Re-run the analysis from `runs.csv` only, with no access to the container.
8. A second machine repeats steps 3–7 for one budget and one policy, and must match.

Seeds: `derive_seed(master_seed, policy_name, project_id, bug_id, replicate)`, master seed
`20261212`. Order is written to the trace.

## 11. Statistical analysis

- Paired by bug, mean over replicates per (bug, policy, budget).
- Difference of means, percentile bootstrap over bugs, 10,000 resamples, 95%, two-sided.
- Positive difference means the first policy has higher top-1 accuracy.
- Bonferroni correction across the two primary contrasts (H2a vs `random`, H2b vs `declared_order`)
  at the medium budget. Claim significance only on the corrected interval.
- Fragility rule, fixed in advance: the result is labelled *dependent on a small number of bugs* if
  dropping the most influential bug shifts the mean by more than 50% of the mean.
- Everything else is descriptive and labelled as such.

## 12. Leakage and fairness controls

| Risk | Control |
| --- | --- |
| Answer key in the input | Selectors see only: class list, test list, static reference map, dev cost table, observed outcomes. A unit test asserts that `classes.modified`, `tests.trigger`, patches, the fixed revision and issue text are absent. |
| Coverage as a shortcut | Never computed on an evaluation bug. Only the development ceiling check uses coverage. |
| Pre-running the suite | No class is executed on an evaluation bug outside an episode. The harness refuses to start if `outcomes.csv` already has rows for an evaluation bug. |
| Order luck | Alphabetic order, and its cost correlation is reported. |
| Policy state across bugs | New policy instance per episode, or stateless. Asserted by a test. |
| Different environments | One image digest, one timezone, one JVM, one machine for every policy. |
| Tuning on evaluation | `likelihood.json` is committed and hashed before evaluation. Dev results are not in the evaluation report. |
| Cherry-picking | Frozen bug list by hash rule; no bug removed after the first episode. |
| Test contamination | Fresh process and fresh checkout per experiment; work directory on `tmpfs`. |
| Wall-clock noise | Costs measured once on dev and looked up, never re-measured for selection. |
| Invalid runs scored as passes | An experiment without an `all_tests` entry is `invalid` and consumes budget. |

## 13. Threats to validity

1. **Model misspecification.** The likelihood is a static-name heuristic. EIG may lose because the
   model is wrong. The calibration and ceiling checks are the evidence; the threat cannot be removed.
2. **Single-fault assumption.** One commit, one class set.
3. **Class granularity.** A correct method in the wrong class counts as wrong.
4. **Weak suites.** Reported test and failure counts per bug.
5. **Four projects, one language, 2005–2015 code.** No general claim beyond them.
6. **Within-project split.** Evaluation shares projects with development, so bug families are
   correlated. A later confirmatory run should be project-disjoint.
7. **Small sample and unbalanced quota.** 24 bugs, 16/8 by project; intervals will be wide, and the
   four-project claim is weaker than the numbers suggest.
8. **Curation bias.** Bugs were selected for a clean, reproducible trigger.
9. **Hash selection.** Unbiased but blind to difficulty.
10. **EIG cost per decision.** Reported, and it must stay far below a test run.
11. **The unit is a class, which is not the framework's native unit.** The auxiliary target is a
    pinned deviation from the CLI. If the validation gate fails, the study drops to methods and the
    cost arm is lost.

## 14. Decision rules

- **Support H2a** if, at the medium Track A budget, `eig_cost_aware − random` in top-1 accuracy has a
  corrected 95% interval with lower bound > 0 **and** the point estimate is at least +8 percentage
  points.
- **Support H2b** under the same rule against `declared_order`; reported separately, and it cannot
  rescue H2a.
- **Support H2d** only if Track B was run and the same rule holds under equal time.
- **Reject** if the point estimate is ≤ 0, or the corrected interval includes 0. The wording is then
  "no evidence of an advantage", never "proven no advantage".
- **Revise** if the direction is negative and the interval excludes 0: the static model is harmful,
  and the next step is a better model, not more data.
- **Inconclusive → do not claim.** A larger run needs a new pre-registration.
- **Never** report the Ochiai comparison as an equal-cost win or loss.
- **Never** merge these results with Phase 1 or Phase 1.1.

## 15. Resources and safety

- Disk cap: 20 GB for the whole setup. Stop and report if exceeded.
- Container: 4 GB RAM, 2 CPUs, `--pids-limit 512`, `--read-only` root, `tmpfs` work directory.
- Network: only during image build. No network at run time, no paid API, no LLM.
- Isolation: no privileged mode, no Docker socket, no host home, no host workspace mount beyond a
  read-only harness copy.
- No automatic changes to any real repository. The checkout is disposable and re-created per
  experiment.
- No credentials are needed or stored.
- Expected wall-clock: unmeasured. The pilot sets it.

## 16. What this protocol will not show

- That CHAOSMIND can debug real software. At most: one selector beats three baselines at finding a
  patch-modified class in four Java libraries.
- That a fix is correct. No repair is attempted.
- That the Phase 1 EIG machinery transfers unchanged. The likelihood model is new.
- Anything about Python, JavaScript, C, flaky tests or CI.

## 17. Order of work

1. Container pre-flight on one development bug. Gate: trigger test fails before and passes after,
   with no network.
2. Auxiliary Ant target and the five-method validation gate. If it fails, switch to the method unit
   and record why.
3. Harness, static reference map, leak-check tests. Gate: a selector input dump has no answer-key
   field.
4. Development run on 16 Lang and Time bugs. Gate: calibration is not absurd, overhead share is
   measured, Track B is declared in or out.
5. Freeze constants, quotas and costs, commit, then run evaluation. No further changes to the
   selector or the model.
6. Analysis from `runs.csv` only, then the report, whatever it says.
