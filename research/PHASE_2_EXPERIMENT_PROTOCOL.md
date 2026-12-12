# Phase 2 — Proposed experiment protocol (not run)

Status: **proposal, 2026-12-12. Nothing in this document has been executed.** It is written so that
another researcher can run it without asking us anything, and so that the result cannot be moved
after the fact. The survey that motivates it is
[PHASE_2_REAL_WORLD_BENCHMARK_SURVEY.md](PHASE_2_REAL_WORLD_BENCHMARK_SURVEY.md).

This protocol is exploratory. It does not revise Phase 1 or Phase 1.1, and its results must be kept
in a separate directory and reported separately.

---

## 1. Research question

> On real Java defects, under a fixed budget of test executions, does cost-aware
> information-guided selection of test classes identify the faulty class more often than random,
> declared-order, or greedy selection?

One sentence of context: this is the Phase 1 question moved from a synthetic task generator to real
bug-fix commits. Nothing else is added.

## 2. Hypotheses

- **H2a (primary).** At the medium budget, `eig_cost_aware` has a higher top-1 fault-localisation
  accuracy than `random`, on bugs it was not designed on.
- **H2b (secondary).** The same comparison holds against a declared (fixed) test order, and against
  a greedy baseline that always picks the test most likely to fail under the current best
  hypothesis.
- **H2c (secondary).** At the lowest budget the advantage is absent or smaller. This is the same
  direction Phase 1 declared, and it is declared again so that a large low-budget result is not
  over-read.

There is no hypothesis about fixing code. No action model exists for real projects, so
`greedy_fix` is not carried over.

## 3. Benchmark

**Defects4J, tag `v3.0.1`, commit pinned in the manifest.** 854 active bugs over 17 projects at that
tag; 10 deprecated bugs are excluded by the benchmark itself and are not used.

### 3.1 Projects

| Split | Projects | Why |
| --- | --- | --- |
| Development | `Lang` (61 active bugs), `Time` (26 active bugs) | Small, fast suites; used to build and debug the harness only |
| Evaluation | `Math` (106 active bugs), `Chart` (count fixed at setup from `active-bugs.csv`) | Not used for any design choice |

`Chart`'s active count is read from `active-bugs.csv` at setup and written to the manifest before
any policy runs. It is not quoted here because the pinned README table was not read in full for
that row.

### 3.2 Bug selection

1. Start from `defects4j pids` and `active-bugs.csv` for the four projects.
2. Keep a bug only if the reproduction gate passes: `defects4j checkout -p P -v <id>b` followed by
   `defects4j test` shows the trigger tests failing, and the same on `<id>f` shows them passing.
   This gate uses the answer key and is applied **identically to every policy**. It is inclusion by
   reproducibility, not selection by outcome.
3. Order the surviving bugs by `sha256(project_id + "-" + bug_id)` and take the first 24 for
   evaluation and the first 16 for development. The hash rule is committed before the gate is run.
4. Write `bugs.csv` with project, bug id, buggy revision hash, fixed revision hash, trigger test
   list, and modified classes. This file is the frozen task list.

The evaluation bugs are never inspected by hand. No bug is removed after a policy has run on it.

### 3.3 Exclusions

- Bugs where the trigger test does not reproduce (gate failure).
- Bugs whose buggy checkout contains a compile error in the pinned container.
- Bugs that are deprecated at `v3.0.1`.
- No exclusion by difficulty, by suite size, or by how any policy performs.

## 4. What an experiment is

**One experiment = run one test class, once, in a fresh JVM, on the buggy revision, and observe
pass/fail plus the failure message.** Nothing else.

| Not an experiment here | Why |
| --- | --- |
| Inspecting a log | Needs a failure first; its cost is real and not modelled |
| Collecting coverage | One full suite run, and it leaks the answer if collected before selection |
| Editing code or adding probes | Changes the subject; forbidden on evaluation bugs |
| Re-running a test to confirm a fix | Verification, not diagnosis |
| Reading the issue report | Leaks the faulty class in many Defects4J bugs |

This restriction is deliberate. A protocol that mixes action types with different costs and
different information content cannot make a fair comparison, and we cannot yet model those
differences honestly.

### 4.1 Cost

Two cost models are reported.

- **Primary: execution count.** Every experiment costs 1. Budgets are 4 and 10 experiments. This
  needs no measurement and cannot be gamed.
- **Secondary: wall-clock.** The cost of a test class is the median wall-clock duration of that
  class measured on **development bugs of the same project**, in the same container, with a fresh
  JVM. Durations are measured once, before the evaluation run, and stored in `costs.csv`. The
  evaluation run never measures a duration it then uses to choose; it looks the value up.

If the development split has no measurement for a class, the project median is used. That case is
counted and reported.

## 5. Hypothesis space and observation model

This is the part that does not exist in the synthetic benchmark, and the part most likely to be
wrong. It is fixed before the run.

- **Hypotheses**: one per top-level source class of the project, taken from `dir.src.classes`.
  Inner classes are folded into the outer class. Hypotheses number in the hundreds per project.
- **Prior**: uniform. No static-analysis prior, no bug-report prior. A non-uniform prior would be a
  second invention on top of the first, and it would be untestable here.
- **Reference map**: for each test class, the set of project classes whose simple name appears in
  the test source, after resolving imports. This is static parsing, no execution, no coverage.
- **Likelihood** for hypothesis `c` and test class `T`:

  ```
  P(fail | c, T) = p_hit   if c is in refs(T)
                 = p_miss  otherwise
  ```

  with `p_hit = 0.6` and `p_miss = 0.05`, fixed a priori and **not tuned on evaluation**. A
  sensitivity analysis over `p_hit ∈ {0.5, 0.7, 0.9}` and `p_miss ∈ {0.01, 0.05, 0.1}` is reported
  as a robustness table. It is never used to pick the headline number.
- **Update**: Bayes over pass/fail. Pass and fail are the only outcomes.
- **EIG**: exact expected entropy reduction of the posterior, computed over the two outcomes.
  Cost-aware score is `EIG / cost`; the cost-blind variant uses `EIG` alone.
- **Stop**: when the budget is spent, or when the MAP posterior reaches 0.9, whichever comes first.
  The stopping rule is identical for every policy.

The model is a deliberate simplification. If it is badly wrong, the EIG policy will lose, and that
is a finding. The protocol does not add machinery to hide it.

## 6. Policies

| Name | Rule | Uses cost | Uses information |
| --- | --- | --- | --- |
| `random` | Uniform over unrun affordable test classes | no | no |
| `declared_order` | Fixed order: alphabetical by fully qualified class name, first unrun | no | no |
| `greedy_fail` | argmax Σ p(h)·P(fail \| h, T): the test most likely to fail now | no | no (exploitation) |
| `eig_cost_blind` | argmax EIG | no | yes |
| `eig_cost_aware` | argmax EIG / cost | yes | yes |

`declared_order` is the runbook baseline: it is what "run the tests in the configured order" means.
It is **not** assumed neutral. Phase 1.1 showed what a helpful order can do, so the analysis reports
the rank correlation between alphabetic position and measured cost, and the accuracy of
`declared_order`, as separate facts.

**External reference, not a competitor in the equal-budget table:** spectrum-based fault
localisation with the Ochiai formula over the full suite (run everything, rank classes by
suspiciousness). It is reported at its own, much higher cost, next to the budgeted policies at the
same cost. This answers "is the subset selector better than just running everything" without
pretending the costs are equal.

## 7. Metrics

Primary:

- **Top-1 fault-localisation accuracy**: MAP class after the budget is in `classes.modified`
  (the minimised patch's class set). One number per bug per episode.

Secondary:

- Top-5 accuracy, and mean reciprocal rank of the first correct class.
- **Experiments to first failing test** (censored at the budget).
- Cost spent, in experiment count and in wall-clock seconds.
- Selection overhead: wall-clock seconds inside `select`, reported separately.
- Calibration: predicted failure probability of the chosen test against the observed outcome.
- **Resolved**: top-1 correct *and* the trigger test appears among the executed tests. This is
  stricter than top-1 alone and is reported beside it.
- Per-family and per-project descriptive tables. No family-level intervals are used to claim
  effects.

## 8. Design and sample size

| Factor | Levels |
| --- | --- |
| Policy | 5 (4 budgeted + `eig_cost_blind`) |
| Budget | 4, 10 experiments |
| Replicate | 5 (policy randomness only; the paired unit is the bug) |
| Evaluation bugs | 24 |
| Development bugs | 16 |

Evaluation episodes: 5 policies × 2 budgets × 5 replicates × 24 bugs = **1,200**. Each episode runs
at most 10 test classes, so at most 12,000 test-class executions, plus 24 full-suite runs for the
Ochiai reference.

Pre-declared sizing rule: the pilot (3 bugs, 1 replicate) measures the median test-class runtime in
the container. If that median is above 5 seconds, replicates drop to 3 and the change is recorded in
the manifest. Bugs are never dropped to fit the schedule.

Replicates matter only for `random`, which is stochastic. Five is a compromise between run time and
a stable random-policy mean; the paired analysis is over bugs, not over replicates.

## 9. Reproducibility procedure

1. Build one image from a pinned `Dockerfile`: Debian base by digest, JDK 11, Git, SVN, Perl,
   `cpanm`, Defects4J at the pinned tag. Maven and Gradle dependency caches are populated during the
   build, when network is allowed once.
2. At run time the container has **no network**: `--network none`.
3. Pre-flight: `defects4j info -p P` and a `defects4j test` on one development bug must match the
   expected trigger outcome. If not, stop; do not run the study.
4. Freeze `bugs.csv`, `costs.csv`, `likelihood.json` (the constants), and `protocol.sha256`
   (this file) before the first evaluation episode.
5. Run: `python -m chaosmind.realworld run --manifest bugs.csv --policies random,declared_order,greedy_fail,eig_cost_blind,eig_cost_aware --budgets 4,10 --replicates 5 --out experiments/phase2/run-<date>`.
   This command does not exist yet. It is the deliverable of a later phase, not of this one.
6. Artifacts: `manifest.json` (image digest, tag, commit, seeds, timezone, machine, start time,
   versions), `runs.csv` (one row per episode, with the executed order), `outcomes.csv` (bug, test
   class, observed outcome, duration), `analysis.json`, `report.md`.
7. Re-run the analysis from `runs.csv` only. The analysis must reproduce the report exactly from
   the stored rows, with no access to the container.
8. A second machine repeats step 4–7 for one budget and one policy, and must match.

Seeds: `derive_seed(master_seed, policy_name, project_id, bug_id, replicate)`, master seed
`20261212`. Order is written to the trace, as in Phase 1.1.

## 10. Statistical analysis

- Paired by bug, using the mean over replicates per (bug, policy, budget).
- Difference of means, percentile bootstrap over bugs, 10,000 resamples, 95% interval.
- Two-sided. Positive difference means the first policy has higher top-1 accuracy.
- Bonferroni correction across the two primary contrasts (H2a against `random`, H2b against
  `declared_order`) at budget 10: report both raw and corrected intervals, and claim significance
  only on the corrected one.
- Fragility rule, fixed in advance, as in Phase 1.1: the result is labelled *dependent on a small
  number of bugs* if dropping the single most influential bug shifts the mean by more than 50% of
  the mean.
- Multiple comparisons elsewhere are descriptive and labelled as such.

## 11. Controls against leakage and unfair comparison

| Risk | Control |
| --- | --- |
| Answer key in the input | Selectors receive only: project class list, test class list, static reference map, dev cost table, observed outcomes so far. A unit test asserts that `classes.modified`, `tests.trigger`, the patch, the fixed revision and the issue text are absent from every selector input. |
| Coverage as a shortcut | Coverage is never computed on an evaluation bug. The reference map is static parsing only. |
| Pre-running the suite | No test class is executed on an evaluation bug outside an episode. The harness refuses to start if `outcomes.csv` already has rows for an evaluation bug at run start. |
| Order leakage from a lucky layout | Alphabetic order is used, not the repository layout, and its cost correlation is reported. |
| Policy state carried across bugs | A new policy instance per episode, or a stateless policy. Asserted by the isolation test. |
| Different environments | One image digest, one timezone, one JVM, one machine for every policy. |
| Tuning on evaluation | Constants in `likelihood.json` are committed and hashed before evaluation. Dev results are not in the evaluation report. |
| Cherry-picking | Frozen bug list by hash rule; no bug removed after the first episode. |
| Test contamination | Fresh JVM per test class; work directory is a fresh `tmpfs`; the buggy checkout is re-created per bug, not shared across policies. |
| Wall-clock noise | Durations measured once on dev and stored; the evaluation run only looks them up. |

## 12. Threats to validity

1. **Model misspecification.** The likelihood is a static-name heuristic. EIG may lose because the
   model is wrong, not because information-guided selection is wrong. The sensitivity table and the
   calibration metric are the evidence for this threat. It cannot be removed by this design.
2. **Single-fault assumption.** Defects4J bugs are fixed by one commit, and the class set is the
   patch's class set. Real faults are often not one class.
3. **Class granularity.** Top-1 over classes is coarse; a correct method inside the wrong class is
   counted wrong. Method-level truth would need the patch diff and would make the candidate space
   very large.
4. **Weak suites.** Some Defects4J suites are weak. The number of tests and the number of failing
   tests per bug are reported so a null result can be read.
5. **Four projects, one language, 2005–2015 code.** A result generalises to those projects at most.
6. **Within-project split.** Evaluation bugs share projects with development bugs. Cost priors are
   per project, which is intended, but bug families inside a project are correlated. A later
   confirmatory run should use project-disjoint splits.
7. **Small sample.** 24 evaluation bugs, with an interval that will be wide. An effect below about
   10 percentage points will read as inconclusive.
8. **Benchmark curation bias.** Bugs were selected for having a clean, reproducible trigger. This
   favours defects with detectable test failures and may favour simpler faults.
9. **Automated selection of the bug list.** The hash rule is unbiased but blind to difficulty; the
   first 24 may be unusually easy or hard, and the interval covers that only through bug variance.
10. **EIG cost per decision.** Computing EIG over hundreds of hypotheses is cheap here but is not
    free. Selection overhead is reported, and it must stay far below the cost of a test run or the
    "saved experiments" claim is misleading.

## 13. Decision rules

Fixed before the run.

- **Support H2a** if, at budget 10, `eig_cost_aware − random` in top-1 accuracy has a corrected 95%
  interval with lower bound > 0 **and** the point estimate is at least +8 percentage points.
- **Support H2b** under the same rule against `declared_order`; H2b is reported separately and
  cannot rescue H2a.
- **Reject** if the interval contains 0 with the point estimate at or below 0, or if the point
  estimate is positive but the corrected interval is wide enough to include 0 — in that case the
  wording is "no evidence of an advantage", not "proven no advantage".
- **Revise** if the direction is negative and the interval excludes 0: then the static model is
  reported as harmful, and the next step is a better likelihood model or a different action model,
  not more data.
- **Inconclusive → do not claim.** A larger run needs a new pre-registration.
- **Never** report the Ochiai comparison as a win or loss on equal cost. It is a different budget.
- **Never** merge these results with Phase 1 or Phase 1.1.

## 14. Resources and safety

- Disk: cap the whole setup at **20 GB**. If the pinned projects plus caches exceed it, stop and
  report; do not silently delete another project.
- Memory: 4 GB for the container, 2 CPUs, `--pids-limit 512`, `--read-only` root with a `tmpfs`
  work directory.
- Network: only during image build, to fetch pinned sources and Maven artefacts. No network at run
  time. No paid API. No LLM.
- Isolation: no privileged mode, no Docker socket, no host home directory, no host workspace mount
  beyond a read-only copy of the harness. Project builds and tests run only inside the container.
- No automatic changes to any real repository. The container's checkout is disposable and is
  re-created per bug.
- Expected wall-clock for the evaluation run: the pilot decides. At a 2 s median class runtime the
  run is about 7 hours of test execution; at 10 s it is about 33 hours. Reported, not promised.
- No credentials are needed or stored. `manifest.json` records versions and seeds only.

## 15. What this protocol will not show

- It will not show that CHAOSMIND can debug real software. It can show, at most, that one selector
  beats three baselines at finding a patch-modified class in four Java libraries.
- It will not show that a fix is correct. No repair is attempted.
- It will not show that the Phase 1 EIG machinery transfers unchanged. The likelihood model is new.
- It will not show anything about Python, JavaScript, C, flaky tests or CI failures.

## 16. Order of work, if approved

1. Container and pre-flight, on one development bug. Gate: trigger test fails before and passes
   after, with no network.
2. Harness, static reference map, and the leak-check tests. Gate: a selector input dump contains no
   answer-key fields.
3. Development run on 16 `Lang` and `Time` bugs. Gate: calibration is not absurd, overhead is small,
   and the reproduction gate passes for all 16.
4. Freeze constants and bug list, commit, then run the evaluation. No further code changes to the
   selector or the model.
5. Analysis from `runs.csv` only, then the report, whatever it says.
