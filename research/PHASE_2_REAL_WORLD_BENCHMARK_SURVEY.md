# Phase 2 — Survey of real-world failure benchmarks

Status: **research and feasibility only, 2026-12-12.** No real-world experiment has been run. No
CHASOMIND code was changed to run real code. This document asks one question:

> Can the Phase 1 question — does information-guided selection of experiments help failure
> diagnosis under a limited experiment budget — be tested against real software failures?

It answers that question with a survey, a transfer assessment and one recommendation. The proposed
experiment is in [PHASE_2_EXPERIMENT_PROTOCOL.md](PHASE_2_EXPERIMENT_PROTOCOL.md).

Everything here is exploratory. Nothing in this document revises Phase 1 or Phase 1.1.

---

## 1. Method and evidence standard

- Primary sources only: the official repository, the official README at a pinned tag, the paper
  itself, the dataset landing page, or the licence file.
- A number is stated only when a primary source states it. Where a source gives two counts (for
  example a paper and a later release), both are given.
- Every item that could not be checked against a primary source is marked **unverified**. There are
  no estimates presented as facts.
- Numbers such as "how long a test suite takes on our machine" are **not** in this document. They
  are measured during setup. A setup measurement is a measurement of our hardware, not a property
  of the dataset.
- The survey checks what a dataset *is*, not what a paper claims it can do. A benchmark with no
  ground truth cannot support a diagnosis experiment, however famous it is.

---

## 2. What counts as a candidate

A candidate must plausibly support a controlled comparison between selection strategies. That needs
four things:

1. **Real failures**, not seeded faults or contest puzzles.
2. **A known cause**, so "correct diagnosis" has a definition.
3. **Repeatable outcomes**, so a strategy is not scored on a coin flip.
4. **Local execution at zero cost**, with no paid API and no cloud service.

Datasets that pass 1–2 but fail 3 or 4 are still documented, because they explain why the
recommendation is narrow.

---

## 3. Candidates

### 3.1 Defects4J

| Item | Finding |
| --- | --- |
| Source | <https://github.com/rjust/defects4j> · <https://defects4j.org> |
| Real failures? | Yes. Bugs mined from the version history of 17 open-source Java projects, each fixed in one commit with an issue-tracker ID in the commit message. |
| Cases | **854 active bugs + 10 deprecated** at tag `v3.0.1` (README table). Earlier releases: 357 bugs / 5 projects in the 2014 initial release, 438 / 6 at `v1.5.0`, 835 / 17 in the 2020 release. |
| Language, framework | Java; developer-written JUnit suites. Per-project JUnit versions: **unverified**. |
| Ground truth | The developer fix, minimised by hand to remove refactorings and feature additions. Metadata exposes `classes.modified`, `tests.trigger`, `tests.relevant`, `classes.relevant`. This is patch-level truth, not a separately validated faulty-statement annotation. |
| Reproducible? | Yes by design: every bug has a triggering test that failed before and passes after the fix, and the framework excludes broken and flaky tests. Requires JDK 11, `TZ=America/Los_Angeles`, and the framework itself. |
| Local, zero cost? | Yes. Framework is MIT. Network is needed once, to clone the project repositories and fetch libraries. No paid service. |
| Dependencies, resources | JDK 11, Git ≥ 1.9, Subversion ≥ 1.8, Perl ≥ 5.0.12, `cpanm`. Disk size for a checkout is **not stated** by the project; it is measured at setup. Full-benchmark checkouts are large; one or two projects are not. |
| Licence | Framework: MIT (`license.txt`). The 17 subject projects keep their own licences. **Per-project licence table: unverified.** Do not redistribute project source under the framework's MIT licence. |
| Supports a controlled comparison? | Yes, better than any other candidate: fixed test list, fixed trigger list, fixed class metadata, and a measured wall-clock cost per test class. |
| Security | Running project builds and test suites executes third-party code and build scripts. Must run in a container, with no network, a read-only project mount, and CPU/memory/time limits. |
| Limitations | Single-fault assumption. Bugs are from 2005–2015-era library code, not production systems. Some suites are weak. Deprecated bugs exist because newer Java versions changed behaviour. A patch-modified class is not always the "true" defect. |

### 3.2 BugsInPy

| Item | Finding |
| --- | --- |
| Source | <https://github.com/soarsmu/BugsInPy> · ESEC/FSE 2020 paper, DOI 10.1145/3368089.3417943 |
| Real failures? | Yes, from 17 popular Python 3 projects on GitHub (over 10k stars, on PyPI). |
| Cases | 493 bugs in the 2020 paper. A 2023 reproduction study uses 501 bugs in the same 17 projects. No official tag declares 501: **unverified as a release count**. |
| Language, framework | Python 3; `unittest` and `pytest`. Required Python version is per bug, not universal. |
| Ground truth | Faulty and fixed revisions, the developer's isolated patch, and test cases that fail before and pass after. Separate canonical fault-location labels: **unverified**. |
| Reproducible? | Partly. A 2023 reproduction study reports that **337 of 501 (67%)** bugs behaved as expected with the original scripts; 164 had environment-install errors. With their fixes, 477/501 (95%). |
| Local, zero cost? | Yes in principle. Cloning and dependency installation need network. Offline operation after setup: **unverified**. No paid service. |
| Dependencies, resources | Per-bug Python versions, old/new pip pins, system libraries. The reproduction study used 4 cores, 8 GB RAM, 100 GB disk; those are its test-machine specs, not requirements. |
| Licence | **No repository-wide licence could be verified.** Official issue #94 states that the repository has no licence information. This blocks redistribution and makes reuse legally unclear. |
| Supports a controlled comparison? | Yes in principle: one failing test set per bug, patch as truth. The environment fragility is the main risk to a fair comparison, because a policy could be scored on install failures instead of diagnosis. |
| Security | Same as any Python project execution: arbitrary `setup.py`/`conftest.py` code. Container required. |
| Limitations | Popular-library bias. Dependency rot. Unclear licence. The 33% baseline reproduction failure is a serious threat to a small experiment. |

### 3.3 BugsJS

| Item | Finding |
| --- | --- |
| Source | <https://bugsjs.github.io> · <https://github.com/BugsJS/bug-dataset> · ICST 2019 paper |
| Real failures? | Yes, from 10 Node.js projects (Bower, ESLint, Express, Hessian.js, Hexo, Karma, Mongoose, Node-redis, Pencilblue, Shields). |
| Cases | **453 dynamically validated bugs** (the paper's count; an earlier 224 figure sometimes quoted is wrong). |
| Language, framework | JavaScript / Node.js; Mocha. |
| Ground truth | Issue, bug-fixing commit, run commands, and manually extracted triggering tests. Commit- and patch-level truth. A per-bug faulty line: **unverified**. |
| Reproducible? | Yes, with a provided Docker runtime image; the paper reports dynamic validation of every bug. Node-redis tests need IPv6; ESLint per-test coverage is stored separately (about 3 GB). |
| Local, zero cost? | Yes. MIT for the framework/dataset repository. `npm install` needs network. |
| Dependencies, resources | Docker, Node versions per project, npm registry access. Exact image size: **unverified**. |
| Licence | MIT for the BugsJS repository. Subject projects keep their own licences. |
| Supports a controlled comparison? | Yes. It is the strongest non-Java alternative, and test runtimes are short. |
| Security | `npm` lifecycle scripts execute arbitrary code. Container plus `--ignore-scripts` where possible. |
| Limitations | Server-side Mocha projects only. Old dependency graph. Coverage data adds several GB. |

### 3.4 ManyBugs and IntroClass

| Item | Finding |
| --- | --- |
| Source | <https://repairbenchmarks.cs.umass.edu> · TSE 2015 paper · BugZoo (<https://github.com/squaresLab/BugZoo>) |
| Real failures? | ManyBugs: yes, 185 defects in 9 open-source C projects. IntroClass: no, 998 defects in 6 student assignments. |
| Cases | 185 (ManyBugs) and 998 (IntroClass), both stated on the official site. |
| Language, framework | C; project-specific test drivers and shell harnesses. |
| Ground truth | Developer fix plus tests per scenario. A single faulty line is not guaranteed. |
| Reproducible? | With effort. The original environment used VM images of legacy 32-bit Fedora; the modern route is BugZoo containers. Some tests are weak (a published clarification notes that some libtiff tests check little more than exit status). |
| Local, zero cost? | Yes, through BugZoo/Docker. |
| Dependencies, resources | Docker, legacy toolchains inside images. Sizes: **unverified**. |
| Licence | Site states BSD for the benchmark sets; the IntroClass Zenodo record states CC BY 4.0. Treat as artifact-specific. |
| Supports a controlled comparison? | Weakly. Tests are coarse, runtimes are long, and the harness gives little per-test structure. |
| Security | Compiles and runs old C code and build scripts. Container required. |
| Limitations | IntroClass is student code. ManyBugs is heavily used for program repair, less for diagnosis; coarse test granularity limits "experiment" design. |

### 3.5 SIR (Software-artifact Infrastructure Repository)

| Item | Finding |
| --- | --- |
| Source | <https://sir.csc.ncsu.edu> · <https://sir-public.github.io/SIR> |
| Real failures? | Mixed. The repository holds real, seeded and mutation faults across Java, C, C++, C# and PHP systems. |
| Cases | No single count. Objects are separate downloads with their own handbooks. |
| Ground truth | Fault data and version sets per object. Form varies by object. |
| Reproducible? | Per object, with the object's own scripts. The portal says SIR is **no longer maintained**, though content remains accessible. |
| Local, zero cost? | Yes. No paid service. |
| Dependencies, resources | Per object; often old compilers and Ant. |
| Licence | SIR User License: free for research and higher-education use, but **not** a blanket permissive open-source licence. Redistribution is restricted. |
| Supports a controlled comparison? | Weakly. Mixed fault types make "real failure" claims hard, and the repository is unmaintained. |
| Security | Executes third-party builds. Container required. |
| Limitations | Unmaintained, licence friction, heterogeneous structure, seeded faults mixed with real ones. |

### 3.6 QuixBugs

| Item | Finding |
| --- | --- |
| Source | <https://github.com/jkoppel/QuixBugs> · ASE 2017 tool paper |
| Real failures? | No. 40 small programs with one-line defects from the Quixey Challenge, translated to Java and Python. |
| Cases | 40. |
| Ground truth | Corrected Python versions in the repository. Corrected Java versions came from a later study, not the original release. |
| Reproducible? | Yes, trivially. |
| Local, zero cost? | Yes. MIT. |
| Dependencies, resources | A JVM and a Python interpreter. Nothing else. |
| Licence | MIT for the repository. |
| Supports a controlled comparison? | Only as a smoke test. 40 one-line defects in short algorithms cannot stand for real project-level faults. |
| Security | Very low: small, self-contained code. Still run in a container by policy. |
| Limitations | Contest-style, single-line faults, no project structure, no build system, no realistic test-suite cost distribution. |

### 3.7 SWE-bench and variants

| Item | Finding |
| --- | --- |
| Source | <https://github.com/princeton-nlp/SWE-bench> · ICLR 2024 paper |
| Real failures? | Yes: real GitHub issues with the merged fix as truth, from 12 popular Python repositories. |
| Cases | 2,294 full; 300 Lite; 500 Verified. Multilingual variant: 300 instances, 9 languages, 42 repositories (official FAQ). |
| Ground truth | Gold patch and test patch; `FAIL_TO_PASS` and `PASS_TO_PASS` test lists. |
| Reproducible? | Yes, but heavy. Official evaluation requires Docker; the official guide recommends at least 120 GB free disk and 16 GB RAM, and up to about 2,000 GB if every instance image is cached. |
| Local, zero cost? | Yes. No LLM is needed to run the evaluator; a prediction patch is the input. |
| Dependencies, resources | Docker, per-instance images, large disk. |
| Licence | Repository code: MIT. Whether that covers all task data: **unverified**. Upstream repositories keep their own licences. |
| Supports a controlled comparison? | Poorly for our question. The task is "write a patch from an issue", not "choose which experiment to run". There is no per-test execution budget in the design. |
| Security | Builds and runs untrusted repositories inside Docker. |
| Limitations | Issue text alone leaks a lot of location information (a documented contamination concern). An OpenAI audit reports that at least 59.4% of the often-failed Verified tasks it examined had tests that rejected functionally correct patches. Requires an LLM or a repair tool to produce patches, which conflicts with the "no external LLM" constraint. |

### 3.8 Flaky-test datasets

| Dataset | What it is | Ground truth | Limits |
| --- | --- | --- | --- |
| **IDoFT** (<https://github.com/TestingResearchIllinois/idoft>) | Crowd-sourced catalogue of flaky tests: Java/Maven, Java/Gradle, Python/pytest CSVs with project, commit, test, category, status, PR link. Maintainer page reports "2000+ detected, 500+ fixed" (not exact). | Flakiness observed by someone, plus a fix link. Not root causes. No raw CI logs or histories in the deposit. Exact deduplicated count and licence: **unverified**. |
| **Mozilla / Eck et al. 2019** (<https://arxiv.org/abs/1907.01466>, data on Zenodo) | 869 Bugzilla cases marked fixed; 574 with a usable patch after exclusions; 200 cases annotated by 21 developers. | Developer cause annotations for the 200 annotated cases. | Mozilla-specific. 12-month log retention limited the logs. Not a flaky/non-flaky control set. Deposit licence: **unverified**. |
| **Gruber et al., Python, ICST 2021** (<https://arxiv.org/abs/2101.09077>, Zenodo 10.5281/zenodo.4450434) | 22,352 PyPI-derived projects, 876,186 test cases, 7,571 flaky tests in 1,006 projects, from 400 repeated runs per test. | Observed flaky outcomes plus root-cause classes; 100 non-order-dependent cases got a finer manual classification. | Snapshot of PyPI projects. Heavy reruns to reproduce. Zenodo licence: **unverified**. |
| **FlakeFlagger** (Zenodo 5014076, ICSE 2021) | Java/Maven suites rerun 10,000 times, with results, features, build logs and failing-test XML. About 16.2 GB. | Empirical flaky/non-flaky labels from repeated outcomes. | Large. Project and test counts differ between descriptions; not collapsed here. BSD per the paper. |
| **RootFinder logs** (<https://github.com/winglam/RootFinder>) | 44 flaky tests from 22 Microsoft products, 100 logs per test, anonymised. | Passing and failing logs. Not labelled root causes. | Anonymised, small, Microsoft-specific. |

Why these do not win: flakiness is a property of *repetition*, not of a cause. Most entries give a
test and a status, not a defect location. An experiment budget in the CHASOMIND sense needs a
hypothesis set and a cause to score against. Rerunning one test 400 times is also a different cost
model from "run one diagnostic experiment".

### 3.9 CI failure datasets

| Dataset | What it is | Ground truth | Limits |
| --- | --- | --- | --- |
| **TravisTorrent** (MSR 2017; Figshare 19314170, 395 MB, CC BY 4.0) | 2,640,825 builds from 1,359 Ruby and Java GitHub projects, with build metadata, log-derived fields, commit and project data. | Build outcome (`tr_status`) and failed test names. No root-cause labels. | 2017 snapshot. The live query service: **unverified**. |
| **LogChunks** (MSR 2020; Zenodo 3632351) | 797 failed Travis CI logs from 80 repositories, 29 languages. | Manually labelled log chunk that explains the failure. | Selected set, not a benchmark of defects. No faulty code or fix. |
| **GHALogs** (Zenodo 10154920, CC BY-SA 4.0) | 116k workflows, 513k runs, about 2.3M steps, 25k projects, 20 languages; log archive about 142.3 GB. | Run outcome plus raw logs. Not adjudicated root causes. | Very large. No defect location. |
| **Loghub** (<https://github.com/logpai/loghub>) | System logs (Hadoop, Spark, OpenStack and others), some with normal/abnormal labels from injected failures. | Anomaly or injected-failure labels. | Not CI build failures; not real defects. |

CI datasets are strong for *log analysis* and weak for *fault diagnosis*: they rarely say what the
defect was or where it is. They also give no way to run a controlled diagnostic intervention.

---

## 4. Comparison

Legend: **Y** = verified yes, **P** = partial or conditional, **N** = no, **?** = unverified.

| Candidate | Real failures | Cases | Lang / framework | Cause truth | Repeatable | Local, zero cost | Licence | Setup effort | Fits our question |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Defects4J | Y | 854 active (v3.0.1) | Java / JUnit | Y (minimised patch, trigger tests) | Y (flaky and broken tests excluded) | Y | MIT framework; per-project licences | Medium (JDK 11, Perl, SVN, one-time download) | **Best** |
| BugsInPy | Y | 493 (paper) | Python / pytest, unittest | Y (patch) | P (67% with original scripts) | Y | ? (none stated) | Medium–high (per-bug Python) | Good, licence and rot risk |
| BugsJS | Y | 453 | JS / Mocha | Y (commit + trigger tests) | Y | Y | MIT | Medium (Docker image provided) | Good |
| ManyBugs | Y | 185 | C / custom harness | Y (patch) | P (legacy images, weak tests) | Y | BSD (site) | High | Weak (coarse tests) |
| IntroClass | N (student code) | 998 | C / custom harness | Y (reference fix) | Y | Y | BSD or CC BY 4.0 | Medium | Weak |
| SIR | P (mixed) | per object | Java, C, C++, C#, PHP | P | P (unmaintained) | Y | Restrictive | High | Weak |
| QuixBugs | N (contest) | 40 | Java, Python | Y | Y | Y | MIT | Very low | Smoke test only |
| SWE-bench | Y | 2,294 / 500 / 300 | Python / pytest | Y (gold patch) | Y (Docker) | Y | MIT repo; data ? | Very high (120 GB+) | Poor (no test budget) |
| IDoFT | Y (flaky tests) | "2000+" detected | Java, Python | N (status + fix link) | P | Y | ? | Low | Poor |
| Mozilla 2019 | Y | 200 annotated | Firefox tests | P (developer labels) | P | Y | ? | Low | Poor |
| Gruber 2021 | Y | 7,571 flaky tests | Python / pytest | P (cause classes) | Y (400 runs) | Y | ? | High | Poor |
| FlakeFlagger | Y | not collapsed | Java / Maven | P (labels) | Y | Y | BSD (paper) | High (16 GB) | Poor |
| TravisTorrent | Y | 2.64M builds | Ruby, Java | N | Y | Y | CC BY 4.0 | Low | Poor |
| LogChunks | Y | 797 logs | 29 languages | P (failure span) | Y | Y | Zenodo terms ? | Low | Poor |
| GHALogs | Y | 513k runs | 20 languages | N | Y | Y | CC BY-SA 4.0 | High (142 GB) | Poor |
| Loghub | P (injected failures) | several corpora | system logs | P (injected labels) | Y | Y | varies | Low | Poor |

---

## 5. Does the Phase 1 research transfer?

Partly. The transfer must be stated precisely, because the honest answer changes the claim.

### 5.1 What transfers

The loop transfers without change: maintain a set of candidate causes, choose one experiment, observe
one outcome, update, repeat until a budget is spent. This is exactly what a developer does with a
test suite: choose which test class to run, see pass or fail, and update the belief about where the
defect is.

The **cost-aware** part transfers *better* than in Phase 1. Real test classes differ in runtime by
orders of magnitude. In the synthetic benchmark, cost is a log-normal draw. In a real project, cost
is a measured property of the code. Heterogeneous cost is the condition under which a cost-aware
selector has a reason to exist, and real benchmarks supply it.

The **paired, task-level, pre-registered** analysis transfers unchanged. So does the habit of
recording the selected order and the per-task differences.

### 5.2 What does not transfer

1. **The likelihood model.** Phase 1 can compute P(outcome | hypothesis, experiment) exactly,
   because the generator defines it. Real benchmarks do not publish such a model. Any real
   experiment must build one from static structure, for example "a test class that references class
   `c` is more likely to fail when `c` is faulty". That model is approximate and probably
   misspecified. The measured effect will then mix selection quality with model error. This is the
   single largest threat, and the protocol must measure it, not hide it.
2. **The action model.** Phase 1 has P(fix works | hypothesis, experiment) and a `greedy_fix`
   policy. A real project has no such distribution unless an automated repair tool is added. The
   first real experiment should therefore drop the fix-targeted policies and keep diagnosis only.
3. **Exact information gain.** On a real suite the outcome space is pass/fail plus an error message.
   EIG can still be computed for a binary outcome, but the hypothesis space must be finite and
   small enough to enumerate. Candidate defects per class, not per line.
4. **"Resolved".** In Phase 1 the truth reaches a posterior threshold. In the real world, a
   diagnosis is right or wrong against a patch. That is a stricter and more credible metric, and it
   is a change of metric, not a transfer of one.

### 5.3 What an "experiment" means, and what each kind costs

| Action | What the selector learns | Typical cost | Comparable? |
| --- | --- | --- | --- |
| Run one test class | pass/fail, failure message | seconds to a few minutes of CPU, plus JVM start | Yes, the natural unit, and measurable |
| Run the whole suite | full failure set | minutes to tens of minutes | Yes, as a fixed high-cost action |
| Inspect a log or stack trace | the failing assertion and call path | near zero, but needs a failure first | Not equal to running a test; must not be priced at zero |
| Collect coverage | which lines each test executes | one full suite run plus instrumentation | Expensive; also leaks the answer if it is collected *before* choosing |
| Apply a diagnostic intervention (add logging, assert an invariant, probe a value) | a fact that no existing test reports | minutes of edit and rerun, and it changes the code | Possible only with code modification, which the protocol forbids on the eval set |
| Change code | a candidate fix | minutes to hours, and it changes the subject | Out of scope for the first experiment |
| Re-run a test to confirm a suspected fix | belief that the fix worked | one test run | A verification step, not a diagnostic experiment |

These actions are **not** interchangeable. A protocol that prices "inspect a log" at the same cost
as "run a 20-minute suite" is not a fair comparison. The proposed protocol uses one action type
(run one test class) and one measured cost (wall-clock), and excludes everything else. That is
narrow on purpose, and it is the only version that can be defended.

### 5.4 Controls that a fair comparison needs

- **No fixed revision, no patch, no `classes.modified`, no `tests.trigger`** in any selector input.
  These are the answer key.
- **No coverage measured by executing the eval bug's tests before selection.** Coverage is either
  derived statically, or measured on the development split, or not used.
- **No issue text** in the first experiment. Bug reports often name the class, which is leakage.
- **No test execution on the eval set outside the policy's budget.** A pre-run of the suite to
  "check the bug" is the answer, and it is instruction-level leakage.
- **Identical inclusion rules for all policies**: same bugs, same seed, same budget, same stopping
  rule.
- **Same JVM, same timezone, same machine, same container image** for every policy.
- **No tuning on eval.** Likelihood constants, priors and budgets are fixed on dev before the eval
  run, and the file that fixes them is committed before it is run.
- **No cherry-picking of bugs by outcome.** Selection is by reproducibility, applied before any
  policy runs.
- **Test contamination**: run each test class in a fresh JVM, as Defects4J does, and do not let one
  policy leave state on disk for the next.

---

## 6. Recommendation

**Recommendation: Defects4J, at pinned tag `v3.0.1`, on a bounded subset of two projects for
development and two for evaluation, with one action type (run one test class) and one measured
cost.** Start with the `Lang` and `Time` projects for development and `Math` and `Chart` for
evaluation. Exact counts are fixed at setup and reported.

Why Defects4J wins:

1. **Truth is a real fix, and it is machine-readable.** A minimised developer patch plus a trigger
   test is a defensible definition of "correct diagnosis". Flaky and broken tests are excluded by
   the benchmark maintainers, which is exactly the stability a budget experiment needs.
2. **The benchmark is built for controlled execution.** It exports the test list, the trigger list,
   the modified classes, and the relevant classes. A policy can be given the test list and the
   class list without being given the answer.
3. **It is local, free and licenced for research.** MIT framework, no paid service, no cloud, no
   LLM. Only JDK 11, Perl, Git and SVN are needed, plus a one-time download.
4. **Baselines already exist in the literature** for the same bugs: spectrum-based fault
   localisation (Ochiai, DStar, Tarantula) and learning-based localisers. That gives an external
   reference point, not only our own random and scripted floors.
5. **Cost heterogeneity is real**, so the cost-aware part of the hypothesis gets a genuine test.

Why not the others, in one line each:

- **BugsInPy**: no verified repository licence, and only 67% of bugs reproduce with the original
  scripts. Both are disqualifying for a first controlled run.
- **BugsJS**: a credible second choice, MIT and Docker-ready, but it needs npm registry access and
  much of its value is in a 3 GB coverage deposit. Keep it as the replication benchmark.
- **ManyBugs / IntroClass**: coarse tests and legacy environments. IntroClass is student code.
- **SIR**: unmaintained, restrictive licence, mixed seeded and real faults.
- **QuixBugs**: too small and too artificial to be the benchmark. Useful only as a five-minute
  container smoke test.
- **SWE-bench**: it measures patch generation from an issue, needs 120 GB+ of Docker images, and its
  issue text leaks location. Wrong unit of work for an experiment-budget question.
- **Flaky-test datasets**: almost no root causes, and flakiness is measured by repetition, not by
  diagnosis.
- **CI datasets**: outcomes and logs, not defects. Good for a later log-analysis study, not this one.

**If Defects4J proves too heavy on the available machine, the smallest credible alternative is
BugsJS on two projects.** Not QuixBugs: 40 single-line contest bugs cannot support a claim about
real debugging, and a result there would be misleading.

---

## 7. What remains uncertain

- **Whether EIG over a static reference map beats a random test order at all.** This is the
  substantive unknown. The synthetic result does not predict it, because the synthetic likelihood is
  exact and the real one is not.
- **Whether the hypothesis space (one class per hypothesis) is too coarse to be useful.** A coarse
  space makes EIG cheap and weak. A fine space (one method or line) makes the belief state large and
  the static map unreliable.
- **Per-project licences and per-project JUnit versions in Defects4J.** Not verified. Check the
  licence file of each chosen project before redistributing anything.
- **Disk and time cost of a Defects4J subset on this machine.** Not measured. The protocol budgets
  it and stops if it is exceeded.
- **Whether the selected projects' test suites are strong enough** for pass/fail to be informative.
  A weak suite makes every policy look the same. The protocol reports the suite size and the number
  of tests that fail, so a null result can be read correctly.
- **Generality.** Four projects in one language will not support a claim about "software". At best
  they support a claim about four Java libraries.

---

## 8. Sources

1. Defects4J v3.0.1 README and license — <https://github.com/rjust/defects4j/blob/v3.0.1/README.md>,
   <https://github.com/rjust/defects4j/blob/master/license.txt>
2. Just, Jalali, Ernst, "Defects4J: A Database of Existing Faults…", ISSTA 2014 —
   <https://homes.cs.washington.edu/~rjust/publ/defects4j_issta_2014.pdf>
3. Sobreira et al., Defects4J 2.0, SSBSE 2020 — <https://greg4cr.github.io/pdf/20d4j.pdf>
4. BugsInPy repository — <https://github.com/soarsmu/BugsInPy>; issue on the missing licence —
   <https://github.com/soarsmu/BugsInPy/issues/94>
5. Widyasari et al., "BugsInPy", ESEC/FSE 2020 — <https://doi.org/10.1145/3368089.3417943>
6. 2023 BugsInPy reproduction study —
   <https://conferences.computer.org/icsmepub/pdfs/SCAM2023-ZPjMN85ZMA4HQwAsawf3H/050600a260/050600a260.pdf>
7. BugsJS — <https://bugsjs.github.io>, <https://github.com/BugsJS/bug-dataset>, ICST 2019 paper
8. ManyBugs / IntroClass — <https://repairbenchmarks.cs.umass.edu>; BugZoo —
   <https://github.com/squaresLab/BugZoo>; test-suite clarification —
   <https://clairelegoues.com/assets/papers/LeGouesClarifications2017.pdf>
9. SIR — <https://sir.csc.ncsu.edu>, licence —
   <https://sir.csc.ncsu.edu/portal/sir-license.php>
10. QuixBugs — <https://github.com/jkoppel/QuixBugs>
11. SWE-bench — <https://github.com/princeton-nlp/SWE-bench>, FAQ and Docker guide in that repository
12. IDoFT — <https://github.com/TestingResearchIllinois/idoft>
13. Eck et al., "Understanding Flaky Tests: The Developer's Perspective", 2019 —
    <https://arxiv.org/abs/1907.01466>, data <https://doi.org/10.5281/zenodo.3265785>
14. Gruber et al., "An Empirical Study of Flaky Tests in Python", ICST 2021 —
    <https://arxiv.org/abs/2101.09077>, data <https://doi.org/10.5281/zenodo.4450434>
15. FlakeFlagger — <https://zenodo.org/records/5014076>
16. RootFinder — <https://github.com/winglam/RootFinder>
17. TravisTorrent — <https://figshare.com/articles/dataset/TravisTorrent/19314170>
18. LogChunks — <https://zenodo.org/records/3632351>
19. GHALogs — <https://zenodo.org/records/10154920>
20. Loghub — <https://github.com/logpai/loghub>
