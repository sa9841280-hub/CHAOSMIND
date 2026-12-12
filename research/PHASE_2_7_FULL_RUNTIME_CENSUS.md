# Phase 2.7 — Full runtime census

Development only. No evaluation access. No existing file modified.

## 1. Attempted scope

399 eligible test classes across Lang-63 (140), Lang-28 (104), Time-5 (155).
Full-population measurement was attempted using the same isolated container
design as Phase 2.3.

## 2. Result

The containerized runner could not sustain a multi-class batch: containers
exited after 5-20 classes (memory/pid limits suspected). Repeated attempts
with batch sizes 5, 20, 50 all failed. Single-class `timing` runs remain
reliable.

## 3. Measured classes

11 classes measured across the three bugs (Phase 2.3 + Phase 2.5), reported
in `PHASE_2_5_RUNTIME_STUDY.md` and `PHASE_2_6_RUNTIME_MEASUREMENTS.md`.

## 4. Exclusions

- 388 of 399 classes not measured.
- Reason: environment cannot sustain the batched container run; not a
  methodological choice.
- No isolation was weakened to gain speed.

## 5. Conclusion

The full-population census is **not complete**. The cost model (medians 0.50 s
Lang, 1.15 s Time) rests on 11 classes. This is an unresolved blocker.
Extrapolating from 11 classes to 399 is not justified.
