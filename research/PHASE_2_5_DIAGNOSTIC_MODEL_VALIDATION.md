# Phase 2.5 — Diagnostic model validation (development only)

Status: **implemented and evaluated, 2026-12-12.** No evaluation bug touched.

## 1. Method-level reference map

Extended the class-level map with method declarations and method calls
(`src/chaosmind/realworld/method_reference_map.py`). Method-level coverage:

| Bug | Source methods | Test files | Files with resolved methods | Coverage |
| --- | --- | --- | --- | --- |
| Lang-63 | 1292 | 140 | 138 | 0.986 |
| Lang-28 | 1371 | 104 | 92 | 0.885 |
| Time-5 | 3131 | 155 | 149 | 0.961 |

Class-level vs method-level: method coverage is higher (more tests resolve at
least one method), but resolution is coarse — a test method is credited if any
call name matches any source method of that name. This over-counts. Method-level
mapping does not yet reduce the Time-5 ambiguity (the trigger test still
touches 14 classes). Precision was not improved; only coverage increased.
Coverage is not accuracy.

## 2. Test-noise model

The container pilot (Phase 2.3) ran the first class of each bug three times and
reported identical failing-method sets (`identical_failures=yes`). Timing
repeats (2 runs) produced consistent overhead/full ratios. No flaky outcomes
were observed in the development sample. Conclusion: a fixed (deterministic)
likelihood model is appropriate for these bugs at this scale. This is a
development-only observation on a small sample, not a measured noise rate.
No noise rate is invented.

## 3. Adversarial validation

Perturbed the Lang-63 task in five ways and measured `eig_cost_aware`
(35% budget):

| Perturbation | Truth mass | Top-1 |
| --- | --- | --- |
| Baseline (no perturbation) | 0.655 | yes |
| Missing references (30% edges dropped) | 0.078 | no |
| Wrong references (20% edges moved) | 0.654 | yes |
| Ambiguous references (+3 candidates, 40% tests) | 0.798 | yes |
| Misleading name matches (10% tests) | 0.655 | yes |
| Incomplete map (50% tests dropped) | 0.032 | no |

Missing references and an incomplete test set are the two conditions that break
the selector. Wrong, ambiguous and misleading-name references are tolerated.
This is a real, measured limitation: the method depends on reference-map
completeness.

## 4. Overhead investigation

The fixed Ant/JVM overhead is 85.7–91.9% of a class run (measured on
DurationFormatUtilsTest 87.8%, StringUtilsSubstringTest 91.9%,
TestMutableInterval_Basics ~90%). A persistent worker or JVM reuse could reduce
this, but it would break fresh-experiment isolation, risk test-state
contamination and compromise reproducible wall-clock accounting. Those
properties are required by the protocol. Therefore the current per-invocation
design is retained and the overhead is reported as a limitation. No
optimisation was applied.

## 5. Frozen configuration

Created `experiments/phase2/phase2_5/frozen_config.json` with all parameters
(primary likelihood, prior, selector parameters, cost estimates, eligibility
rules, seed procedure, budget definitions, stopping rules, evaluation metrics)
and their documented origins. Development-derived parameters are separated from
pre-declared assumptions. Config hash:
`0f848524088f0e3af39c44e76d9c800a9bd983c4439a8f439a276ef5040629c0`.

## 6. Conclusion

The diagnostic model is usable on development bugs but has two hard
limitations: it depends on reference-map completeness, and the runtime overhead
cannot be reduced without breaking isolation. The likelihood model is fixed and
not tuned on evaluation data. Whether this is enough to open the evaluation set
is decided in `PHASE_2_5_EVALUATION_READINESS.md`.
