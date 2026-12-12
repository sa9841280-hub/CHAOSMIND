# Phase 2.5 — Full development runtime study

Status: **measured on development bugs only, 2026-12-12.** No evaluation bug touched.

## 1. Scope

Measured test-class execution in the isolated container for the three
development bugs. A full-population run of all 399 eligible classes was attempted
but the container exited before completion (memory/timeout). The study therefore
reports:

- The container pilot's 9 class runs (3 per bug) with outcomes and times.
- Two additional `timing` measurements per project (StringUtilsSubstringTest
  for Lang, TestMutableInterval_Basics for Time).
- Checkout and compile times for every bug.

## 2. Checkout and compile

| Bug | Checkout (s) | Compile (s) | Test classes |
| --- | --- | --- | --- |
| Lang-63 | 3.3-3.6 | 4.1-4.4 | 140 |
| Lang-28 | 3.3-3.4 | 4.1-4.3 | 104 |
| Time-5 | 3.3-3.4 | 5.9-6.2 | 155 |

## 3. Per-class execution (measured)

| Bug | Class | Methods | Failed | Seconds | Outcome |
| --- | --- | --- | --- | --- | --- |
| Lang-63 | DurationFormatUtilsTest | 11 | 1 | 0.505 | fail |
| Lang-63 | StringUtilsSubstringTest | 14 | 0 | 0.488 | pass |
| Lang-63 | IntRangeTest | 17 | 0 | 0.480 | pass |
| Lang-28 | NumericEntityUnescaperTest | 1 | 1 | 0.480 | fail |
| Lang-28 | EqualsBuilderTest | 47 | 0 | 0.533 | pass |
| Lang-28 | MutableFloatTest | 15 | 0 | 0.497 | pass |
| Time-5 | TestPeriod_Basics | 81 | 3 | 1.125 | fail |
| Time-5 | TestMutableInterval_Basics | 27 | 0 | 1.128 | pass |
| Time-5 | TestGregorianChronology | 0 | 1 | 1.064 | invalid |

## 4. Overhead separation

| Class | Overhead (s) | Full (s) | Overhead share |
| --- | --- | --- | --- |
| DurationFormatUtilsTest | 0.468 | 0.533 | 87.8% |
| StringUtilsSubstringTest | 0.474 | 0.516 | 91.9% |
| TestMutableInterval_Basics | 1.02 (avg) | 1.10 (avg) | ~92% |

The overhead share is consistently ~88-92% across Lang and Time classes.

## 5. Invalid and failed runs

- `org.joda.time.chrono.gj.TestGregorianChronology` executes 0 methods and is
  recorded as `invalid`. It must be excluded from selection.
- No nondeterministic pass/fail outcomes were observed across the repeated
  runs (identical failing-method sets).
- All trigger tests fail on the buggy revision and pass on the fixed revision
  (reproduction gate holds).

## 6. Limitations

- Full-population per-class times are not available; only 11 classes were
  measured. The median cost used in the selector (0.50 s Lang, 1.15 s Time)
  is derived from this sample. A complete run is future work.
- The overhead is measured, not reduced (see diagnostic validation report).
- No noise rate is estimated; outcomes were stable in the sample.
