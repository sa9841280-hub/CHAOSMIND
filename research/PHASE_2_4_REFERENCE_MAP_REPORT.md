# Phase 2.4 — Static test-to-source reference map (development bugs only)

Status: **implemented and evaluated on the three development bugs, 2026-12-12.**
No evaluation bug was touched. The map is built from source text only.

## 1. Method

For each development bug the buggy revision was checked out inside the isolated
container and extracted to the host for read-only static analysis. A Python
module (`src/chaosmind/realworld/reference_map.py`) parses every `.java` file and
records:

- package declaration
- single imports
- wildcard (`.*`) imports
- static imports
- class/interface/enum declaration, superclass and implemented interfaces
- capitalized type tokens referenced in the body
- reflection usage (`Class.forName`, `getMethod`, `getDeclaredField`, `.getClass()`)

A test class is mapped to candidate source classes using, in order:

1. Name match: `FooTest` / `TestFoo` -> `Foo`.
2. Single imports that resolve to a source class.
3. Wildcard imports: source classes in that package whose simple name is used.
4. Same-package source classes whose simple name is used.
5. Superclass and interfaces if they are source classes.
6. Any referenced capitalized type that is a source class, if unambiguous.

A test is "unmapped" if no candidate is found. A reference is "ambiguous" if a
simple name resolves to more than one source class (for example `NumberUtils`
appears in two packages, or `Nest` in the enum tests).

No bug patch, modified-class list or test outcome was used to build the map.

## 2. Results

| Bug | Source classes | Test classes | Mapped | Coverage | Unmapped | Ambiguous tests | Tests with >1 candidate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Lang-63 | 77 | 140 | 130 | 0.929 | 10 | 54 | 51 |
| Lang-28 | 88 | 104 | 92 | 0.885 | 12 | 0 | 48 |
| Time-5 | 157 | 155 | 143 | 0.923 | 12 | 0 | 138 |

Reflection-using test classes: Lang-63 = 16, Lang-28 = 13, Time-5 = 26.

## 3. Trigger-test mapping (development only, for calibration)

| Bug | Trigger test class | Candidate source classes |
| --- | --- | --- |
| Lang-63 | `org.apache.commons.lang.time.DurationFormatUtilsTest` | `DateFormatUtils`, `DurationFormatUtils` (ambiguous) |
| Lang-28 | `org.apache.commons.lang3.text.translate.NumericEntityUnescaperTest` | `NumericEntityUnescaper` (unambiguous) |
| Time-5 | `org.joda.time.TestPeriod_Basics` | 14 classes including `Period`, `PeriodType`, `BasePeriod`, `MutablePeriod`, `PeriodFormat` (highly ambiguous) |

## 4. Unmapped tests

Unmapped classes are not failures of the map; they are test suites, testbed
helper classes and container classes that do not reference a source class by
name:

- Lang-63: `AllLangTestSuite`, `LangTestSuite`, `BuilderTestSuite`,
  `ExceptionTestSuite`, `MathTestSuite`, `MutableTestSuite`, `TextTestSuite`,
  `TimeTestSuite`, plus `Extended2Enum` (in two packages).
- Lang-28: 12 classes under `org.apache.commons.lang3.reflect.testbed.*`
  (test fixtures, not tests of a source class).
- Time-5: `TestAll*` suite classes, `TestJulianDayOfMonthField`,
  `TestJulianMonthOfYearField`, and two mock classes.

## 5. Ambiguity

- Lang-63 has 54 tests with ambiguous references, caused by duplicate simple
  names across packages (`enums` vs `oldenum`, and `NumberUtils` in two
  packages). The map records all candidates; it does not guess.
- Lang-28 and Time-5 have no ambiguous simple-name collisions, but Time-5's
  trigger test still maps to 14 candidates because Joda Time's `Period` API is
  used pervasively by many classes in one package. This is a real limitation:
  a reference map alone cannot localize a fault inside a tightly coupled
  package.

## 6. Known limitations

1. The parser is regex-based, not a Java front end. It misses references
   through inherited members, reflection beyond the listed calls, and
   fully-qualified names used inline without imports.
2. The map is coarse: test class -> set of source classes. It does not map
   individual test methods to source methods.
3. Name collisions are reported, not resolved. Any downstream selector must
   treat a candidate set, not a single class.
4. The map says nothing about whether a test actually fails; that is measured
   separately in the container.
5. Coverage numbers are for the development bugs only. They are not claimed
   for evaluation bugs.

## 7. Reproducibility

- Module: `src/chaosmind/realworld/reference_map.py`
- Inputs: extracted buggy revisions of Lang-63, Lang-28, Time-5
- Outputs: `experiments/phase2/phase2_4/refmap_*.json` and `refmap_*.md`
- Tests: `tests/test_reference_map.py` (2 tests, skipped if checkouts absent)
- Full suite: 161 tests pass.
