# Phase 2.7 — Wrong-reference detection

Development only. No evaluation access. No existing file modified.

## 1. Detection criterion

A reference set is flagged unreliable if `reference_completeness < 0.9` OR
post-selection confidence < 0.30.

## 2. Results (Lang-63 adversarial cases)

| Condition | Ref completeness | Confidence | Flagged |
| --- | --- | --- | --- |
| none (benign) | 1.000 | 0.655 | no |
| missing | 0.769 | 0.078 | yes |
| wrong | 1.000 | 0.404 | no |
| ambiguous | 1.000 | 0.995 | no |
| misleading_name | 1.000 | 0.928 | no |
| incomplete | 1.000 | 0.296 | yes |

Detection rate on adversarial cases: 2/5. False alarms on benign: 0/1.

## 3. Fundamental limitation

Incorrect references (swapped edges) and misleading-name references cannot be
detected: the map looks complete and confidence stays high. The system has no
independent ground truth to compare against. This is a fundamental limitation,
not a tuning issue.
