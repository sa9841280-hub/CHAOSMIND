# Phase 2.7 — Method-level mapping precision

Development only. No evaluation access. No existing file modified.

## 1. Available ground truth

Per-test ground truth ("does this test exercise the buggy class") cannot be
established without dynamic tracing or patches. This phase did not run dynamic
tracing. Therefore precision and recall against true exercise are **unknown**.
Coverage (0.885-0.929) is not presented as precision.

## 2. Candidate-set statistics (reproduced from Phase 2.6)

| Bug | Tests | Mapped | Mean candidates | Ambiguity rate | Unmapped rate |
| --- | --- | --- | --- | --- | --- |
| Lang-63 | 140 | 130 | 1.49 | 0.364 | 0.071 |
| Lang-28 | 104 | 92 | 1.66 | 0.462 | 0.115 |
| Time-5 | 155 | 143 | 9.63 | 0.890 | 0.077 |

## 3. Time-5 candidate explosion

Root cause: the reference map uses method-name matching. `org.joda.time.Period`
declares many methods (toString, toStandardX, plus inherited Object methods),
and Time's test classes call common method names (get, equals, toString) that
match many classes. Static imports, inheritance and overloaded methods are not
the main driver; broad method-name matching is. Nested classes and reflection
play a minor role. The map does not distinguish receiver types, so a call
`x.get()` matches every class declaring `get`.

## 4. Conclusion

Mapping precision is unknown (no independent ground truth). Candidate-set size
and ambiguity rate are the measurable quality signals and both are poor for
Time-5. This is a fundamental limitation of the name-based matcher.
