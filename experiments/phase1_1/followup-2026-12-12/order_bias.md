# Phase 1.1 — order-bias follow-up

**Exploratory. Not a confirmatory result.** Generated from `analysis.json`; do not edit by hand.

- Run id: `followup-2026-12-12`
- Runs: 17280, errors: 0, replicates: 30
- Policies: scripted, scripted_shuffled, eig_cost_aware, random
- Statistic: percentile bootstrap over tasks, 10000 resamples, paired by task, 95%; positive mean_diff means the first policy is better

## BCCT by policy

| split | budget | policy | tasks | BCCT | 95% CI | accuracy | resolved | experiments | selection ms |
|---|---|---|---|---|---|---|---|---|---|
| dev | low | scripted | 24 | 1.017 | [0.913, 1.139] | 0.301 | 0.071 | 0.957 | 0.004 |
| dev | low | scripted_shuffled | 24 | 1.024 | [0.913, 1.148] | 0.225 | 0.014 | 1.031 | 0.019 |
| dev | low | eig_cost_aware | 24 | 1.017 | [0.913, 1.139] | 0.342 | 0.071 | 1.118 | 0.100 |
| dev | low | random | 24 | 1.024 | [0.913, 1.149] | 0.207 | 0.006 | 1.057 | 0.006 |
| dev | medium | scripted | 24 | 2.183 | [1.938, 2.453] | 0.521 | 0.224 | 1.806 | 0.007 |
| dev | medium | scripted_shuffled | 24 | 2.369 | [2.117, 2.658] | 0.285 | 0.060 | 2.147 | 0.041 |
| dev | medium | eig_cost_aware | 24 | 2.184 | [1.944, 2.449] | 0.542 | 0.222 | 2.165 | 0.252 |
| dev | medium | random | 24 | 2.368 | [2.113, 2.663] | 0.283 | 0.056 | 2.056 | 0.009 |
| dev | high | scripted | 24 | 3.258 | [2.769, 3.815] | 0.740 | 0.561 | 2.682 | 0.010 |
| dev | high | scripted_shuffled | 24 | 4.262 | [3.770, 4.823] | 0.471 | 0.192 | 3.747 | 0.076 |
| dev | high | eig_cost_aware | 24 | 3.241 | [2.762, 3.798] | 0.733 | 0.514 | 2.983 | 0.320 |
| dev | high | random | 24 | 4.285 | [3.814, 4.824] | 0.457 | 0.182 | 3.761 | 0.015 |
| eval | low | scripted | 24 | 0.979 | [0.889, 1.087] | 0.361 | 0.040 | 1.008 | 0.004 |
| eval | low | scripted_shuffled | 24 | 1.021 | [0.913, 1.141] | 0.310 | 0.007 | 1.069 | 0.021 |
| eval | low | eig_cost_aware | 24 | 0.984 | [0.896, 1.087] | 0.307 | 0.036 | 1.018 | 0.091 |
| eval | low | random | 24 | 1.017 | [0.913, 1.134] | 0.314 | 0.011 | 1.053 | 0.005 |
| eval | medium | scripted | 24 | 2.129 | [1.904, 2.387] | 0.572 | 0.254 | 1.858 | 0.008 |
| eval | medium | scripted_shuffled | 24 | 2.343 | [2.108, 2.607] | 0.415 | 0.074 | 2.276 | 0.045 |
| eval | medium | eig_cost_aware | 24 | 2.113 | [1.872, 2.379] | 0.617 | 0.260 | 1.944 | 0.215 |
| eval | medium | random | 24 | 2.348 | [2.116, 2.609] | 0.393 | 0.053 | 2.267 | 0.010 |
| eval | high | scripted | 24 | 3.168 | [2.685, 3.722] | 0.744 | 0.550 | 2.475 | 0.009 |
| eval | high | scripted_shuffled | 24 | 4.215 | [3.770, 4.708] | 0.500 | 0.201 | 3.776 | 0.072 |
| eval | high | eig_cost_aware | 24 | 3.129 | [2.623, 3.694] | 0.715 | 0.560 | 2.478 | 0.268 |
| eval | high | random | 24 | 4.185 | [3.747, 4.671] | 0.531 | 0.239 | 3.758 | 0.016 |

## Paired BCCT differences

Positive means the first policy spent less. Task-level paired bootstrap, 95%.

| split | budget | comparison | mean diff | 95% CI | task wins | excludes 0 |
|---|---|---|---|---|---|---|
| dev | low | scripted vs scripted_shuffled | 0.007 | [0.000, 0.018] | 2/24 | no |
| dev | low | eig_cost_aware vs scripted_shuffled | 0.007 | [0.000, 0.019] | 2/24 | no |
| dev | low | eig_cost_aware vs scripted | 0.000 | [-0.000, 0.001] | 1/24 | no |
| dev | low | scripted_shuffled vs random | 0.001 | [0.000, 0.002] | 1/24 | no |
| dev | medium | scripted vs scripted_shuffled | 0.185 | [0.034, 0.385] | 6/24 | yes |
| dev | medium | eig_cost_aware vs scripted_shuffled | 0.184 | [0.034, 0.391] | 6/24 | yes |
| dev | medium | eig_cost_aware vs scripted | -0.001 | [-0.028, 0.021] | 2/24 | no |
| dev | medium | scripted_shuffled vs random | -0.000 | [-0.012, 0.011] | 3/24 | no |
| dev | high | scripted vs scripted_shuffled | 1.004 | [0.571, 1.493] | 14/24 | yes |
| dev | high | eig_cost_aware vs scripted_shuffled | 1.021 | [0.579, 1.529] | 13/24 | yes |
| dev | high | eig_cost_aware vs scripted | 0.017 | [-0.068, 0.136] | 6/24 | no |
| dev | high | scripted_shuffled vs random | 0.023 | [-0.027, 0.081] | 5/24 | no |
| eval | low | scripted vs scripted_shuffled | 0.042 | [0.000, 0.125] | 1/24 | no |
| eval | low | eig_cost_aware vs scripted_shuffled | 0.037 | [0.000, 0.111] | 1/24 | no |
| eval | low | eig_cost_aware vs scripted | -0.005 | [-0.014, 0.000] | 0/24 | no |
| eval | low | scripted_shuffled vs random | -0.004 | [-0.011, 0.000] | 0/24 | no |
| eval | medium | scripted vs scripted_shuffled | 0.213 | [0.049, 0.438] | 7/24 | yes |
| eval | medium | eig_cost_aware vs scripted_shuffled | 0.230 | [0.050, 0.484] | 7/24 | yes |
| eval | medium | eig_cost_aware vs scripted | 0.016 | [-0.002, 0.048] | 4/24 | no |
| eval | medium | scripted_shuffled vs random | 0.005 | [-0.006, 0.016] | 6/24 | no |
| eval | high | scripted vs scripted_shuffled | 1.047 | [0.584, 1.580] | 14/24 | yes |
| eval | high | eig_cost_aware vs scripted_shuffled | 1.086 | [0.598, 1.663] | 14/24 | yes |
| eval | high | eig_cost_aware vs scripted | 0.039 | [-0.010, 0.095] | 7/24 | no |
| eval | high | scripted_shuffled vs random | -0.030 | [-0.069, 0.008] | 5/24 | no |

## Per-family differences at the medium budget

| split | family | tasks | scripted | shuffled | cost-aware | declared-order advantage | cost-aware over shuffled |
|---|---|---|---|---|---|---|---|
| dev | balanced | 2 | 1.854 | 2.091 | 1.859 | 0.237 | 0.232 |
| dev | easy | 2 | 1.200 | 1.320 | 1.200 | 0.120 | 0.120 |
| dev | flat-cost | 2 | 2.800 | 2.800 | 2.800 | 0.000 | 0.000 |
| dev | hard | 2 | 2.100 | 2.100 | 2.100 | 0.000 | 0.000 |
| dev | high-cost-spread | 2 | 2.015 | 2.695 | 2.131 | 0.681 | 0.564 |
| dev | many-experiments | 2 | 3.290 | 4.157 | 3.207 | 0.867 | 0.950 |
| dev | many-hypotheses | 2 | 2.800 | 2.800 | 2.800 | 0.000 | 0.000 |
| dev | model-error | 2 | 2.100 | 2.100 | 2.100 | 0.000 | 0.000 |
| dev | noisy | 2 | 2.100 | 2.100 | 2.100 | 0.000 | 0.000 |
| dev | skewed-prior | 2 | 1.741 | 2.062 | 1.715 | 0.321 | 0.346 |
| dev | spiky-prior | 2 | 2.100 | 2.100 | 2.100 | 0.000 | 0.000 |
| dev | very-noisy | 2 | 2.100 | 2.100 | 2.100 | 0.000 | 0.000 |
| eval | balanced | 2 | 1.516 | 2.008 | 1.507 | 0.492 | 0.501 |
| eval | easy | 2 | 1.400 | 1.347 | 1.400 | -0.053 | -0.053 |
| eval | flat-cost | 2 | 2.800 | 2.800 | 2.800 | 0.000 | 0.000 |
| eval | hard | 2 | 2.100 | 2.100 | 2.100 | 0.000 | 0.000 |
| eval | high-cost-spread | 2 | 2.663 | 2.798 | 2.657 | 0.135 | 0.141 |
| eval | many-experiments | 2 | 2.722 | 3.864 | 2.545 | 1.142 | 1.319 |
| eval | many-hypotheses | 2 | 2.001 | 2.723 | 1.998 | 0.722 | 0.725 |
| eval | model-error | 2 | 2.100 | 2.100 | 2.100 | 0.000 | 0.000 |
| eval | noisy | 2 | 2.100 | 2.100 | 2.100 | 0.000 | 0.000 |
| eval | skewed-prior | 2 | 1.948 | 2.072 | 1.948 | 0.123 | 0.123 |
| eval | spiky-prior | 2 | 2.100 | 2.100 | 2.100 | 0.000 | 0.000 |
| eval | very-noisy | 2 | 2.100 | 2.100 | 2.100 | 0.000 | 0.000 |

## Generator construction check

- Tasks inspected: 48
- Tasks where experiment 0 is more informative than experiment 1: 22
- Tasks where experiment 0 is more informative than the rest: 47 of 48
- Mean prior EIG, experiment 0 minus the rest: 0.367 nats

| position | tasks | mean outcomes | mean prior EIG (nats) | mean cost | mean fix success |
|---|---|---|---|---|---|
| 0 | 48 | 2.417 | 0.514 | 1.051 | 0.462 |
| 1 | 48 | 2.500 | 0.436 | 0.919 | 0.344 |
| 2 | 48 | 2.458 | 0.253 | 0.968 | 0.406 |
| 3 | 48 | 2.625 | 0.031 | 0.922 | 0.387 |
| 4 | 44 | 2.818 | 0.028 | 0.943 | 0.357 |
| 5 | 44 | 3.500 | 0.063 | 1.162 | 0.496 |
| 6 | 16 | 3.250 | 0.000 | 1.116 | 0.390 |
| 7 | 16 | 3.750 | 0.000 | 1.031 | 0.396 |
| 8 | 4 | 3.000 | 0.000 | 0.871 | 0.287 |
| 9 | 4 | 3.000 | 0.000 | 1.173 | 0.362 |
| 10 | 4 | 3.000 | 0.000 | 0.790 | 0.271 |
| 11 | 4 | 4.000 | 0.000 | 1.096 | 0.334 |

## Influence of single tasks

Leave-one-task-out mean of the paired BCCT difference.

| comparison | tasks | full mean | leave-one-out range | most influential task | shift |
|---|---|---|---|---|---|
| dev/low/scripted_vs_scripted_shuffled | 24 | 0.007 | [0.002, 0.007] | dev-high-cost-spread-00 | 0.005 |
| dev/low/eig_cost_aware_vs_scripted_shuffled | 24 | 0.007 | [0.002, 0.007] | dev-high-cost-spread-00 | 0.005 |
| dev/low/eig_cost_aware_vs_scripted | 24 | 0.000 | [-0.000, 0.000] | dev-high-cost-spread-00 | 0.000 |
| dev/low/scripted_shuffled_vs_random | 24 | 0.001 | [0.000, 0.001] | dev-many-experiments-00 | 0.001 |
| dev/medium/scripted_vs_scripted_shuffled | 24 | 0.185 | [0.118, 0.196] | dev-many-experiments-00 | 0.067 |
| dev/medium/eig_cost_aware_vs_scripted_shuffled | 24 | 0.184 | [0.110, 0.195] | dev-many-experiments-00 | 0.075 |
| dev/medium/eig_cost_aware_vs_scripted | 24 | -0.001 | [-0.008, 0.009] | dev-high-cost-spread-00 | -0.010 |
| dev/medium/scripted_shuffled_vs_random | 24 | -0.000 | [-0.004, 0.002] | dev-high-cost-spread-00 | 0.003 |
| dev/high/scripted_vs_scripted_shuffled | 24 | 1.004 | [0.849, 1.048] | dev-many-experiments-00 | 0.155 |
| dev/high/eig_cost_aware_vs_scripted_shuffled | 24 | 1.021 | [0.857, 1.066] | dev-many-experiments-00 | 0.163 |
| dev/high/eig_cost_aware_vs_scripted | 24 | 0.017 | [-0.031, 0.032] | dev-many-hypotheses-01 | 0.048 |
| dev/high/scripted_shuffled_vs_random | 24 | 0.023 | [0.006, 0.033] | dev-skewed-prior-00 | 0.017 |
| eval/low/scripted_vs_scripted_shuffled | 24 | 0.042 | [0.000, 0.043] | eval-many-experiments-00 | 0.042 |
| eval/low/eig_cost_aware_vs_scripted_shuffled | 24 | 0.037 | [0.000, 0.039] | eval-many-experiments-00 | 0.037 |
| eval/low/eig_cost_aware_vs_scripted | 24 | -0.005 | [-0.005, 0.000] | eval-many-experiments-00 | -0.005 |
| eval/low/scripted_shuffled_vs_random | 24 | -0.004 | [-0.004, 0.000] | eval-many-experiments-00 | -0.004 |
| eval/medium/scripted_vs_scripted_shuffled | 24 | 0.213 | [0.123, 0.227] | eval-many-experiments-00 | 0.090 |
| eval/medium/eig_cost_aware_vs_scripted_shuffled | 24 | 0.230 | [0.125, 0.244] | eval-many-experiments-00 | 0.105 |
| eval/medium/eig_cost_aware_vs_scripted | 24 | 0.016 | [0.002, 0.018] | eval-many-experiments-00 | 0.015 |
| eval/medium/scripted_shuffled_vs_random | 24 | 0.005 | [0.001, 0.009] | eval-many-experiments-00 | -0.004 |
| eval/high/scripted_vs_scripted_shuffled | 24 | 1.047 | [0.869, 1.095] | eval-many-experiments-00 | 0.178 |
| eval/high/eig_cost_aware_vs_scripted_shuffled | 24 | 1.086 | [0.889, 1.135] | eval-many-experiments-00 | 0.197 |
| eval/high/eig_cost_aware_vs_scripted | 24 | 0.039 | [0.020, 0.050] | eval-many-experiments-00 | 0.019 |
| eval/high/scripted_shuffled_vs_random | 24 | -0.030 | [-0.038, -0.021] | eval-high-cost-spread-01 | -0.009 |