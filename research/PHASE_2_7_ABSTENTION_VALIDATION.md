# Phase 2.7 — Abstention validation

Development only. No evaluation access. No existing file modified.

## 1. Threshold

Existing threshold 0.30 (frozen/candidate configs unchanged). Evaluated on
Lang-63 adversarial cases.

## 2. Results

| Mode | Base wrong? | Abstained? | Outcome |
| --- | --- | --- | --- |
| none | no | no | correct confident |
| missing | yes | yes | correct abstention |
| wrong | yes | no | incorrect confident |
| ambiguous | no | no | correct confident |
| misleading_name | no | no | correct confident |
| incomplete | no | yes | unnecessary abstention |

Counts: correct abstentions 1, unnecessary abstentions 1, incorrect confident
decisions 1, correct confident 3.

## 3. Conclusion

The 0.30 threshold catches missing references but misses wrong references and
over-abstains on incomplete maps. Confidence is not accuracy. The threshold
was not tuned on evaluation data (none accessed). No change is proposed to the
frozen or candidate config.
