# Phase 2.6 — Robustness results

Development only.

## 1. Suite coverage

Adversarial cases: missing, wrong, ambiguous, misleading_name, incomplete,
none, plus empty test selection and large candidate sets (Time-5). Noisy
outcomes were not simulated because the harness outcomes are deterministic
given ground truth; the noise model from Phase 2.5 reported stable outcomes.

## 2. Results

See `experiments/phase2/phase2_6/robustness.json`. Summary: abstention fired
exactly on the two cases where the base selector also failed (missing,
incomplete). Confidence matched truth mass on all cases (no overconfidence).
The proposed model did not improve posterior mass.

## 3. Failure cases where the proposed solution also fails

- Wrong references: proposed still runs and reports confidence 0.40; abstention
  does not fire (confidence >= 0.30). The model cannot know the references are
  wrong. This is a real, unresolved limitation.
- Time-5 candidate explosion: not addressed; the proposed model still selects
  and reports high confidence on a near-uniform likelihood.

## 4. Conclusion

Abstention prevents the worst confident-wrong decisions but does not fix
mapping errors. The model is more honest, not more accurate.
