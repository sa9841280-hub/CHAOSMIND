# Phase 2.1 — Protocol audit

Status: **audit complete, 2026-12-12. The pilot did not run.** See
[PHASE_2_1_PILOT_RESULTS.md](PHASE_2_1_PILOT_RESULTS.md) for the environment blocker.

This audit reads the pinned Defects4J `v3.0.1` source and the Ant manual, and checks the Phase 2
protocol against them. It found one defect that invalidates the proposed experiment unit, and
several smaller defects. The corrections are in
[PHASE_2_EXPERIMENT_PROTOCOL.md](PHASE_2_EXPERIMENT_PROTOCOL.md).

Evidence standard: every claim below points to a file at tag `v3.0.1` (commit
`6d54320e0db5a357f9ab38a8e4d2e5aead7e1c09`), to the Ant manual, or to a command output. Nothing here
was confirmed by executing a Defects4J command, because no isolated environment exists on this
machine yet. Statements about runtime are therefore marked **unmeasured**.

---

## 1. Summary of findings

| # | Question | Finding | Effect on the protocol |
| --- | --- | --- | --- |
| F1 | Can a complete test class be run? | **No, not through the supported CLI or its Ant property.** The CLI requires `class::method`, and the property that selects a class always carries a method value. | The unit as written is unsupported. Replaced (see §3). |
| F2 | Does one command run all methods of a class? | Only in principle, through an Ant target. The CLI cannot reach it. | Same as F1. |
| F3 | Fresh JVM per class? | **No.** JUnit runs in the Ant JVM (`fork="no"`). A new JVM exists per command invocation, not per class. | "Fresh JVM per class" is false. |
| F4 | Is build/setup overhead included? | **Yes.** The target depends on `compile.tests` and `update.all.tests` on every invocation. | Every experiment pays fixed overhead. Must be measured and reported. |
| F5 | Machine-readable output? | **Partly.** `failing_tests` holds failures only; `all_tests` holds every executed test. Exit status is 0 even when tests fail. | The harness must parse files and verify execution, not trust exit codes. |
| F6 | Can classes contaminate each other? | Not across command invocations. Within one invocation, a new classloader per class, but one shared JVM. | Re-checkout per bug; never batch classes from different bugs. |
| F7 | Is the static likelihood model reliable? | Unknown, and the naive form has six named failure modes. | It stays the primary model, with development-only checks and a stated ceiling. |
| F8 | Is the eval selection balanced? | The old rule could give Chart a small share. | Project-stratified selection with a fixed quota per project. |

---

## 2. Evidence

### 2.1 The command-line interface

`framework/bin/d4j/d4j-test` parses `getopts('t:w:rs:')` and calls
`$project->run_tests($fail_tests, $SINGLE_TEST)`. Its own documentation says: "Only run this single
test method … Format: `<test_class>::<test_method>`".

`framework/core/Project.pm:570` (`run_tests`) enforces that format:

```perl
$single_test =~ /([^:]+)::([^:]+)/ or die "Wrong format for single test!";
$single_test_opt = "-Dtest.entry.class=$1 -Dtest.entry.method=$2";
return $self->_ant_call_comp("run.dev.tests", "-DOUTFILE=$out_file $single_test_opt");
```

There is no option for a class. Passing `Class::` dies on the regex. Passing a bare class name dies
too. So **one class is not a runnable unit through `d4j test`**.

### 2.2 The Ant target

`framework/projects/defects4j.build.xml:107-130`:

```xml
<target name="run.dev.tests" depends="compile.tests,update.all.tests" ...>
    <junit printsummary="yes" haltonfailure="no" haltonerror="no" fork="no" showOutput="true">
        ...
        <formatter classname="edu.washington.cs.mut.testrunner.Formatter" usefile="false" />
        <test name="${test.entry.class}" methods="${test.entry.method}" if="test.entry.class" />
        <batchtest unless="test.entry.class">
            <fileset refid="all.manual.tests" />
        </batchtest>
    </junit>
```

Three consequences:

1. **`fork="no"`.** JUnit runs inside the JVM that Ant started. The Ant manual states that the
   `fork` attribute defaults to "off", and that when the task is not forked, `reloading` (default
   `true`) makes Ant use a **new classloader for each test class**. So a class-level run would share
   one JVM. A method-level run in its own `d4j test` invocation does get a fresh JVM, because the
   invocation starts a new Ant process.
2. **The `methods` attribute.** The Ant manual states: "If the methods attribute is used but no test
   method is specified, then no test method from the suite will be executed." Ant leaves an
   undefined property as the literal `${test.entry.method}`, and an empty value is still a value. So
   setting `test.entry.class` alone runs **no tests**, not all tests. The class-only path is closed
   in both directions.
3. **Overhead is inside the measurement.** The target depends on `compile.tests` and
   `update.all.tests`. Each experiment therefore pays Ant startup, a JVM start, a compile up-to-date
   check and a test-file scan. The projects define their own `compile.tests` (for example
   `Chart.build.xml:115` and `Closure.build.xml:56`), so the cost of that step is project-specific.

### 2.3 Output

`framework/lib/formatter/src/edu/washington/cs/mut/testrunner/Formatter.java` writes two plain-text
streams:

- `OUTFILE` (default `failing_tests`): one `--- <class>[::<method>]` line plus a stack trace per
  failure. `Utils::get_failing_tests` parses exactly this.
- `ALLTESTS` (default `all_tests`): in `startTest`, one line per executed test.

`Utils::clean_test_results` deletes both at the start of every `d4j test`
(`Constants.pm:350-351`).

Because `haltonfailure="no"`, `d4j test` exits 0 when tests fail, and prints `Failing tests: N`. A
JVM crash or a build error can leave `failing_tests` empty and still exit 0 in some paths. **An
empty failure file is therefore not proof of a pass.** A pass must be established by finding the
executed method in `all_tests` and not in `failing_tests`.

### 2.4 Isolation

- Between experiments: a new process per `d4j test` invocation, so no static state and no JVM heap
  carry over.
- Within one invocation that runs several classes: one JVM, new classloader per class. Static state
  held outside class loaders (system properties, files, ports, threads) can still leak.
- On disk: test artifacts accumulate in the working directory. A fresh checkout per bug is
  mandatory, and a policy's run must not leave files that the next policy sees.

### 2.5 Metadata used by the protocol

Confirmed present in the tagged tree: `active-bugs.csv` per project, `trigger_tests/<bug>`,
`modified_classes/<bug>.src`, `failing_tests/<revision>`, `relevant_tests/<bug>`,
`loaded_classes/<bug>.test`, `patches/`. Sizes for the four chosen projects: 6.8 MB (Lang), 3.8 MB
(Time), 3.9 MB (Math), 16 MB (Chart).

---

## 3. Correction: the experimental unit

The Phase 2 unit was "one complete test class in a fresh JVM". Both halves are wrong. The unit is
redefined as follows.

**Primary unit: one test class, run as one command through a pinned auxiliary Ant target.**

- The target is a small file committed to this repository. It imports the framework's build file and
  defines one target that reuses the framework's classpath, instrumented classes and formatter, but
  calls `<test name="${test.entry.class}"/>` **without** the `methods` attribute, so all methods of
  the class run.
- Rationale: it is the only way to keep the class as the unit, and the class is the action a
  developer actually takes. Using a method instead would price every experiment at the fixed
  overhead, because a single method usually runs for milliseconds while Ant and the JVM need
  seconds.
- Validation gate, before any policy runs: for five development methods, the auxiliary target must
  return the same failure list as `d4j test -t Class::method`. If it does not, the protocol falls
  back to the secondary unit.

**Secondary unit (fallback): one test method, run by `d4j test -t Class::method`.**

- Fully supported, no new code, fresh JVM per experiment.
- Consequence: cost becomes nearly constant (fixed overhead), so the cost-aware arm of the study
  cannot be tested. If the fallback is used, Track B is dropped and the report says so.

Consequences that apply to both:

1. "Fresh JVM" is a property of the process, not of the class. The protocol now says: one process
   per experiment, one JVM per process, classloaders recreated per class.
2. Fixed overhead is charged to every experiment. It is measured in the pilot and reported as a
   share of total time.
3. An experiment is valid only if the executed methods appear in `all_tests`. Otherwise it is
   recorded as `invalid`, not as a pass, and it still consumes budget.
4. The `failing_tests` file is authoritative for outcomes; the exit code is not.

---

## 4. Correction: the budget

The Phase 2 protocol mixed an experiment-count budget with a per-second cost model. That is
incoherent: with a count budget, dividing by cost has no budget meaning. The two comparisons are now
separate.

### Track A — equal experiment count

- All policies run exactly N classes (4 and 10).
- Cost still enters the score of `eig_cost_aware`, which maximises EIG per predicted second. But the
  stopping rule ignores time. So under Track A the cost-aware policy optimises **information per
  second of work, not total time spent**. It cannot win by being cheap, and it can lose by picking
  cheap classes that are uninformative. That is the honest description of what it optimises, and
  the report must say it.
- Runtime is reported beside accuracy, not used to stop.

### Track B — equal wall-clock

- All policies receive the same measured time budget, in seconds of experiment execution.
- Predicted costs come from development bugs only (median per class, per project; project median as
  fallback). The evaluation run never measures a time it then uses to choose.
- An experiment whose predicted cost exceeds the remaining budget is skipped. If no class is
  affordable, the episode stops. If the actual run overruns, it finishes and is charged at its
  actual time; the episode then stops. Overruns are counted and reported.
- Track B is only analysed if the pilot shows that fixed overhead is less than half of the median
  experiment cost. If overhead dominates, Track B is declared uninformative in advance, and no claim
  about cost-aware superiority under equal time is made.

The threshold rule is fixed now, before any measurement, so that it cannot be chosen after seeing
the result.

---

## 5. Correction: project-stratified selection

Old rule: one hash-sorted list of Math and Chart, take 24. That can under-represent Chart, which has
26 active bugs against Math's 106.

New rule, fixed before any run:

| Split | Project | Active bugs (v3.0.1) | Quota |
| --- | --- | ---: | ---: |
| Development | Lang | 61 | 10 |
| Development | Time | 26 | 6 |
| Evaluation | Math | 106 | 16 |
| Evaluation | Chart | 26 | 8 |

Procedure, per project and independently:

1. Read `active-bugs.csv` for the project.
2. Rank every bug by `sha256("20261212|<project>|<bug_id>")`, ascending.
3. Walk the ranking and keep a bug only if the reproduction gate passes (trigger tests fail on `<id>b`
   and pass on `<id>f`). Stop at the quota.
4. Write the kept bugs, the excluded bugs and the reason for each exclusion to `bugs.csv` and
   `exclusions.csv`.

Notes:

- The quota is filled per project. A project never borrows quota from another. If a project cannot
  fill its quota because too many bugs fail the gate, the shortfall is reported and the quota is
  lowered for that project only; the analysis then reports the achieved counts.
- The gate uses the answer key, but it is applied identically to every policy and before any policy
  runs. It is inclusion by reproducibility, not by outcome.
- No evaluation bug is inspected by hand, and none is removed after the first episode.
- Provisional, pre-gate lists from this rule are in the pilot document. They become final only after
  the gate.

Why 16/8 rather than proportional (about 19/5): five Chart bugs would give a useless per-project
table, and the per-project table is one of the declared secondary outputs. 16/8 keeps both projects
visible and is fixed before any result is seen. The cost is that the study is not a proportional
sample of the two projects, which is stated as a limitation.

---

## 6. Correction: the likelihood model

The primary model stays as declared (uniform prior, static reference map, `p_hit = 0.6`,
`p_miss = 0.05`). The audit found six ways it can be wrong, and each gets a development-only check.

| Failure mode | What breaks | Development-only check |
| --- | --- | --- |
| Fully qualified names and imports | `import a.b.C` gives `C`; wildcard imports give no name; same-package use gives no import | Count test classes whose map is empty; count wildcard imports |
| Inheritance and interfaces | A test that uses a subclass exercises a superclass that its source never names | Compare static maps with `loaded_classes/<bug>.test` on development bugs (that file is framework output, available without running) |
| Nested classes | `Outer.Inner` in source, `Outer$Inner` on disk | Fold `$` to the outer class and count folded entries |
| Several classes per test | The map is a set, so the likelihood is flat across them | Report map-size distribution (median, 90th percentile) |
| Reflection and string lookups | `Class.forName("a.b.C")` names the class only in a string | Count string-literal matches and add them to the map (declared rule: exact FQN only) |
| Name collisions | `Foo` in two packages makes the simple-name match ambiguous | Resolve through imports; on ambiguity, treat the test as referencing all candidates and count the cases |
| Tests with no references | Empty map means the test cannot discriminate, so the posterior never moves | Count those tests and exclude them from the selectable pool only if the count is material; report either way |

The calibration check is on development bugs only: for the first k executed classes per bug, compare
predicted `P(fail)` with the observed outcome. Report Brier score and a reliability table by decile.

A ceiling check, on development bugs only: build the reference map from measured coverage instead of
static parsing, and run the same selector with that map. The difference between the static map and
the coverage map is the price of the approximation. It is reported as a ceiling, never as a result,
and coverage is never computed on an evaluation bug.

The primary model is not changed by any of these checks. Sensitivity analyses over `p_hit` and
`p_miss` stay separate and cannot move the headline number. No evaluation outcome is used to fit,
select or repair the model.

---

## 7. What the audit could not verify

- The runtime of any class, the overhead of `d4j test`, and the overhead share. **Unmeasured.**
- Whether the auxiliary Ant target reproduces `d4j test` outcomes. **Untested.** It is a pilot gate.
- Whether Ant's literal-property behaviour produces "no methods" in this exact build file, as the
  manual implies. **Read from the manual, not observed.**
- The size of the project checkouts and the initial download. **Unmeasured.**
- Whether the four projects' test suites are strong enough to discriminate hypotheses. Unknown until
  the pilot measures the number of failing tests per bug.

---

## 8. Decision

**B — needs another protocol revision.**

Reasons, in order:

1. The experiment unit was not supported by the tool. It is now redefined, but the replacement needs
   a validation gate that has not been run.
2. The pilot did not run, so there is no measurement of overhead, runtime, repeatability or
   isolation on this machine. The blocker is the missing isolated Linux environment, not the
   benchmark.
3. Track B is conditional on a measured overhead share. Until that is measured, no cost-aware claim
   can be planned.

A is not justified. C is not justified either: the benchmark is available, free, MIT-licensed and
fits on the machine once a container runtime exists. The next gate is the container pre-flight, then
the five-method validation, then a three-bug pilot.
