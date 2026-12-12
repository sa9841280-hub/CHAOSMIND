# Phase 2.7 — Final readiness

Development only. No evaluation access. No existing file modified.

## 1. Open blockers

1. Mapping precision unknown (no independent ground truth; candidate-set
   explosion on Time-5).
2. Wrong references cannot be detected.
3. Full-population cost measurement incomplete (11 of 399 classes).
4. Abstention threshold 0.30 misses wrong references and over-abstains.

## 2. Frozen and candidate config hashes (unchanged)

- Frozen: 0f848524088f0e3af39c44e76d9c800a9bd983c4439a8f439a276ef5040629c0
- Candidate: fc3c9f742a34e839f08c8790af4df645415bb9117766d502c5a0ad5152d94529

No new configuration was created in this phase.

## 3. Decision

**C. The diagnostic model is unsuitable and requires fundamental redesign.**

Reasoning: the two core components — the reference map and the cost model —
cannot be validated to the required standard. Mapping precision is unknown and
likely poor (Time-5: 9.63 candidates/test). Wrong references are undetectable.
The cost model covers 11 of 399 classes. Abstention does not fix either. The
likelihood model is fixed and not tuned on evaluation data, but its inputs are
unreliable. Proceeding to evaluation would measure mapping and cost noise, not
the selector. A redesign of the reference-mapping approach (e.g., type-aware
resolution) is needed before any further development phase.
