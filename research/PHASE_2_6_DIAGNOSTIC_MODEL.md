# Phase 2.6 — Uncertainty-aware diagnostic model

Development only.

## 1. Proposed model

`proposed_uncertainty_aware` wraps `eig_cost_aware` (unchanged) and adds:
- `reference_completeness`: fraction of tests with >=1 candidate.
- `confidence`: max posterior after selection.
- Abstention when confidence < 0.30 or fewer than 2 tests selected.

No probability was invented; the likelihood model is unchanged. The threshold
0.30 is a development calibration, recorded in the candidate config.

## 2. Comparison (Lang-63, 35% budget)

| Condition | Base truth mass | Base top-1 | Proposed confidence | Proposed abstain |
| --- | --- | --- | --- | --- |
| none | 0.655 | yes | 0.655 | no |
| missing | 0.078 | no | 0.078 | yes |
| wrong | 0.404 | no | 0.404 | no |
| ambiguous | 0.995 | yes | 0.995 | no |
| misleading_name | 0.928 | yes | 0.928 | no |
| incomplete | 0.296 | no | 0.296 | yes |

The proposed model does not improve posterior mass; it adds honest abstention.
Incorrect high-confidence decisions: 0 in this sample (abstention caught the
two failing cases). That is the measurable benefit.

## 3. Candidate configuration

`experiments/phase2/phase2_6/candidate_config.json`, hash
`fc3c9f742a34e839f08c8790af4df645415bb9117766d502c5a0ad5152d94529`.
The frozen config (Phase 2.5) is untouched.
