# Phase 2.6 — Failure analysis

Development only. No evaluation access.

## 1. Mechanisms

| Condition (Phase 2.5) | Truth mass | Top-1 | Mechanism | Origin |
| --- | --- | --- | --- | --- |
| Missing references (30% edges dropped) | 0.078 | no | The truth class loses all its test edges; its posterior stays near prior. | Mapping |
| Incomplete map (50% tests dropped) | 0.032 | no | Too few informative tests; budget cannot recover evidence. | Mapping + selector budget |
| Wrong references (20% edges moved) | 0.40-0.65 | sometimes no | Distractor classes gain edges; posterior splits. | Mapping |
| Ambiguous references (+3 cands) | 0.80-1.00 | yes | Extra candidates dilute but truth keeps edges. | Mapping |
| Misleading name matches (10%) | 0.65-0.93 | yes | Single distractor rarely dominates. | Mapping |
| Time-5 candidate explosion | n/a | n/a | Mean 9.63 candidates per test; the likelihood is near-uniform. | Mapping (method-name ambiguity) |

## 2. Detection

- `reference_completeness` (fraction of tests with >=1 candidate) detects incomplete maps.
- Posterior confidence (`max posterior`) detects weak evidence after selection.
- The selector cannot detect a wrong edge (it has no ground truth); it only sees likelihoods.
- Abstention is the safe response when confidence < 0.30 or fewer than 2 tests selected.

## 3. Should it abstain or continue?

- Missing references / incomplete map: abstain (evidence cannot support a diagnosis).
- Wrong / ambiguous / misleading: continue, but report confidence; the posterior is the best available estimate.

## 4. Not a constant-tuning fix

The failures originate in mapping completeness, not in the likelihood epsilon or budget. Changing constants cannot add missing edges. The fix is uncertainty handling and (future) better mapping, not tuning.
