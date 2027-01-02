# Removing a calibration date never crosses .95

[Plan](id-dayomit-plan.md) · [Code](id_dayomit.py) · [Calibration](id-dayomit-cuts.csv) · [Evaluation](id-dayomit-blocks.csv)

The [training-only rule](id-daygate-plan.md) uses the fourth highest
absent score at BLE (194 scores) and third highest at SAV (133).
Eight of nine BLE dates and three of seven SAV dates contribute
absences. Removing one date's held-out scores gives the following ranges.

| Training pool | Test | Original cutoff | Single omissions | Dates changing cutoff |
|---|---|---:|---:|---:|
| BLE | SAV | .806131 | .753747–.806131 | 2/9 |
| SAV | Both BLE panels | .976550 | .976550–.996615 | 1/7 |

The BLE minimum follows removal of 26 August 2019. The SAV maximum
follows removal of 2 April 2020, shrinking the pool to 97 and changing
the rank from third to second. Removing flagged 17 April 2019 also
leaves 97, but removes one score above the original threshold and
preserves the cutoff. The remaining fold models can still have trained
on the omitted date. No alternative thresholds were tested on feedback.

## The pooled feedback gain reverses after exclusions

Removing 17 April 2019 takes away 12 gains in 39 blocks, turning
83 → 89 perfect original blocks into **77 → 71**. Removing one
more date leaves net changes from −23 to +11, positive only when
also dropping 5 November 2019 or 14 April 2020. In extra BLE the
geometry exclusion removes six losses in 481 blocks on 28 October 2019.

| Retained test | Blocks | Exact .95 → calibrated | Gains / losses | False on unseeded .95 → calibrated |
|---|---:|---:|---:|---:|
| BLE | 501 | 77 → 39 | 0 / 38 | 1 → 0 of 129 |
| SAV | 300 | 0 → 32 | 32 / 0 | 0 → 1 of 53 |
| Extra BLE | 971 | 34 → 22 | 1 / 13 | 7 → 3 of 136 |

No retained panel meets all criteria. SAV increases false issues,
and extra BLE exceeds 2% even after reducing them. These are frozen
predictions on reused inferred tracks. The [#3168 screen](id-bandcopy-adeondays.md)
affects evaluation only. Calibration sensitivity above is separate.

After [day gate](id_daygate.py) writes both private logs, run
`python3 -IB experiments/id_dayomit.py ../inputs`. The script checks
the [inventory](id-bandcopy-adeondays-inventory.csv) digest. Cutoffs
are displayed to 12 decimals, with full precision for comparisons.
