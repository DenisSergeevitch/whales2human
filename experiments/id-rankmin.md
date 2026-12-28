# Larger training groups reduce disagreement but miss one offset comparison

[Plan](id-rankmin-plan.md) · [Code](id_rankmin.py) · [All common-row comparisons](id-rankmin.csv)

All three minima retained **22 and 21 forward rows** in the two sw090a/b bouts on March 31, 2015. The comparison keeps all earlier measurements. Errors are mean absolute errors in ticks of 1/120 ms. The offset adds the median training difference between tags to the current predictor.

| Bout | Minimum per group | Low / high on a | Low / high on b | Disagree | a → b | b → a | Offset either way |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 3, 4 or 5 | 3 / 19 | 3 / 19 | 0/22 | 3.36 | 3.63 | 4.05 |
| 2 | 3 | 8 / 13 | 16 / 5 | 8/21 | 48.24 | 9.89 | 46.48 |
| 2 | 4 | 8 / 13 | 9 / 12 | 1/21 | 48.21 | 4.57 | 46.48 |
| 2 | 5 | 9 / 12 | 9 / 12 | 2/21 | 48.76 | 4.24 | 46.48 |

In bout two, both larger minima changed seven b assignments. Minimum five also changed one a assignment in the first six comparisons. The [#3327 suffix](../theories/current/pulse-anchor.md) correctly reports 14 agreements out of the last 15 at both larger minima. Across the whole bout, equal high counts at minimum five still conceal two disagreements.

The planned general advantage fails. The two-rank fits improve b → a error, yet the offset wins a → b at every minimum in bout two. No agreement screen or target-dependent exclusion was applied. A larger minimum can absorb a rare group. With both bouts on one date and paired availability known retrospectively, these counts cannot validate a caller assignment. Checking on separately localized calls would help distinguish recorder effects.

## Replay

Follow the [#3321 source instructions](paired-profiles/README.md#inputs) for [S19A](../SOURCES.md#s19a-retagged-deployment), the Dominica Sperm Whale Project observations retagged by Assayag et al., and @lemonleks' [#3074 catalogue](https://github.com/DenisSergeevitch/whales2human/pull/3074). In an external directory keep the S19A subdirectory and name the catalogue `coda-pairs-62225543.csv`. The program creates temporary symlinks for [the pinned reader](paired-profiles/views.py). Run `python3 -IB experiments/id_rankmin.py "$INPUTS"` with Python 3.11.

The replay checks every minimum-three rank and both predictions against [#3321](paired-profiles/models.py) and all six suffix summaries against [#3327](pulse-anchor/stress.txt). In the CSV, eligible_min fixes the row set and fit_min specifies the fitted group floor. Changes count label flips relative to three on those same rows.
