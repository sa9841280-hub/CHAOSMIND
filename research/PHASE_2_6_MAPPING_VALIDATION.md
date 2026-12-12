# Phase 2.6 — Mapping validation

Development only. Ground truth for mapping rules is not derived from patches;
candidate-set statistics are reported because independent per-test ground truth
is not available without evaluation data.

## 1. Candidate-set statistics

| Bug | Tests | Mapped | Mean candidates | Ambiguity rate | Unmapped rate | Tests listing truth class |
| --- | --- | --- | --- | --- | --- | --- |
| Lang-63 | 140 | 130 | 1.49 | 0.364 | 0.071 | 1 |
| Lang-28 | 104 | 92 | 1.66 | 0.462 | 0.115 | 1 |
| Time-5 | 155 | 143 | 9.63 | 0.890 | 0.077 | 40 |

## 2. Interpretation

- Coverage (0.885-0.929) is not accuracy. A test can be "mapped" to the wrong
  class and still count as covered.
- Time-5 has a mean of 9.63 candidates per test: the method-name matcher
  explodes on large classes. This is the candidate explosion that saturates
  Time-5 (posterior mass 1.000 for all policies).
- Only 1 test lists the truth class for Lang-63/Lang-28 because the map is
  class-level in the candidate construction; the truth class appears in many
  tests' candidate sets indirectly through shared method names in Time-5 (40).

## 3. Conclusion

Mapping quality is the dominant weakness. Candidate-set size and ambiguity rate
are the right metrics to track, not coverage. Method-level precision needs work
that this phase did not complete.
