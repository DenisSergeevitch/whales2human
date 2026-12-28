# The SAV refit added 48 false BLE assignments and withdrew 21

[Plan](id-bandcopy-adeonchanges-plan.md) · [Code](id_bandcopy_adeonchanges.py) · [Stages](id-bandcopy-adeondays-changes-stages.csv) · [Per date](id-bandcopy-adeondays-changes-days.csv) · [Transitions](id-bandcopy-adeondays-changes-transitions.csv)

The [T-1570 refit audit](id-bandcopy-adeondays.md) reported 141 to 166 false assignments where neither candidate matched the inferred track. Removing the April 17, 2019 SAV test rows by itself **removed two**. Refitting on six SAV training dates instead of seven added a net 27 on the unchanged BLE queries. The other six SAV test dates used unchanged BLE training and had exactly identical probabilities.

| Stage | Queries | Correct represented | Wrong represented | Held represented | False neither | Held neither |
|---|---:|---:|---:|---:|---:|---:|
| Original | 22,314 | 2,806 | 5 | 10,021 | 141 | 9,341 |
| Remove test rows only | 19,692 | 2,349 | 5 | 9,138 | 139 | 8,061 |
| Also refit | 19,692 | 2,330 | 8 | 9,154 | 166 | 8,034 |

## Which threshold changed the decision?

The frozen TAS gate needs the higher mean at least .80 and the lower at most .20. On 8,200 common neither queries, false issues rose from 1.70% to 2.02%. Of 48 new issues, 47 previously missed only the high gate and one missed both. All 21 withdrawals now missed only the low gate. The winner stayed the same in all 69 transitions. No pair of issued actions swapped the winning candidate. This comparison concerns actions and leaves changes of preferred candidate inside joint holds uncounted.

| Neither action | Added | Withdrawn | Net |
|---|---:|---:|---:|
| Recent | 17 | 12 | +5 |
| Older | 31 | 9 | +22 |

On the 11,492 common represented queries, the refit added 70 correct and three wrong assignments and withdrew 89 correct ones. Of the 89 withdrawals, 82 missed only the low gate and seven only the high gate. This is a separate outcome from the forced-choice improvement.

## Concentration over BLE test dates

| UTC | Before | Added | Withdrawn | After |
|---|---:|---:|---:|---:|
| 2018-11-29 | 0 | 0 | 0 | 0 |
| 2018-12-18 | 43 | 21 | 5 | 59 |
| 2019-08-26 | 24 | 7 | 4 | 27 |
| 2019-10-15 | 0 | 0 | 0 | 0 |
| 2019-10-30 | 44 | 7 | 7 | 44 |
| 2019-11-05 | 2 | 0 | 0 | 2 |
| 2020-04-14 | 3 | 2 | 0 | 5 |
| 2020-06-08 | 12 | 8 | 1 | 19 |
| 2020-06-15 | 10 | 3 | 4 | 9 |

December 18 accounted for 16 of the 27 net additions. Removing each retained date's paired changes in turn left +11 to +28 without another refit. Queries reuse clicks. The gate compares provisional local track labels, and these differences do not establish independent errors on named animals.

Match by recorder, UTC date and five ordered indices. All retained labels matched exactly and each date reproduced the original evaluator's gate counts. The removed date's after columns are zero by construction. Use the same [derived caches and environment](id-bandcopy-adeondays.md#replay). The script checks cache hashes and reads no audio.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_bandcopy_adeonchanges.py ../inputs
```
