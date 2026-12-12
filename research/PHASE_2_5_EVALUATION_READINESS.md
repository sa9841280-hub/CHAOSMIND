# Phase 2.5 — Evaluation-readiness audit

Status: **audit complete, 2026-12-12.** No evaluation bug was accessed or run.

## 1. Checklist

| Item | Status | Evidence |
| --- | --- | --- |
| Leakage prevention | Pass | Policy view excludes ground truth; `check_isolation()` validates field set; no eval bug touched in Phases 2.3-2.5 |
| Reference-map correctness | Partial | Class-level coverage 0.885-0.929 on dev bugs; method-level coverage higher but coarse; ambiguity reported |
| Ground-truth separation | Pass | Modified class used only for scoring on dev bugs; never used to build the map |
| Cost-model reliability | Partial | 11 classes measured; medians used for unmeasured; full population not measured |
| Test-noise stability | Pass (small sample) | 3 repeats per bug: identical failing-method sets; no flaky outcomes observed |
| Statistical analysis | Pass | Bootstrap CIs, paired-by-task, pre-registered in Phase 1; applies to real-world extension |
| Reproducibility | Pass | SHA-256-derived seeds; identical traces on repeat; config hashed |
| Resource requirements | Pass | 4 GB RAM, 2 CPUs, 3 GB /work tmpfs, ~203 MB peak disk per bug; no network |
| Security controls | Pass | 10/10 preflight checks; no host mounts, no socket, no credentials, caps dropped |

## 2. Open items before evaluation

1. Full-population per-class cost measurement (only 11 of 399 classes measured).
2. Method-level reference precision (current method map over-counts).
3. A second development phase is not strictly required; the instrument is
   usable but the cost model is coarse.

## 3. Decision

**B. Diagnostic model requires another development phase.**

Reasoning: the selector works on development bugs and beats random, but the
cost model is based on 11 of 399 classes, the method-level map over-counts,
and the Time-5 task saturates under the coarse likelihood model. Opening the
evaluation set now would risk measuring the cost-model noise rather than the
selector. One more development phase should complete the per-class measurements
and tighten the method map before evaluation.
