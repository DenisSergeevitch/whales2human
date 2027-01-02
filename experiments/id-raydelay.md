# The elevation gap predicts how far apart the two delays are

On the six comparable dates, the surface-path calculation missed the
absolute delay difference by **47.29 ms** on average. Replacing the
observed difference with one from another query that day gave
**183.99 ms**. Both scores ignore which path arrived first. The gain
survived each date omission (99.23–151.22 ms) and met the
[planned descriptive test](id-raydelay-plan.md).

| AMAR705 vertical | MAE | Other query | Signed MAE | MAE with equal query weights |
|---|---:|---:|---:|---:|
| Published lean | 47.29 | 183.99 | 52.96 | 64.00 |
| Upright mast | 47.24 | 184.37 | 52.88 | 63.99 |

All errors are in ms. The first three measures average dates equally.
Within each date, queries have equal weight and each query averages
its pairs. The control averages over every other query and every
pair within that donor. It gives the expected error under reassignment
without self matches. This comparison asks whether size carries
information beyond order. It does not test random assignment of
physical paths.

## What counted

We used [#3536](https://github.com/DenisSergeevitch/whales2human/pull/3536)
early rivals without any continuation filter. All 77 unordered pairs
in 71 recording pairs on eight dates admitted finite positive ranges
under both verticals. October 29 and November 3 each had one query
and no same-day donor. This left 69 queries and 75 pairs for both
sides of the comparison. With the published lean the lower direction
arrived earlier in 69 of 77 pairs. All eight reversals remained in
the calculation. The recorded lag is A minus B, so the signed target
is the lower direction's lag minus the higher one's.

The [daily table](id-raydelay.csv) shows lower error than the control
on all six days. November 2 contributed 28 queries with 107.34 ms
error versus 208.33 ms. November 4 had only four, with 34.86 ms
versus 358.88 ms. The CSV's `all_mae` includes singleton days,
`mae` uses comparable queries and `macro_mae` gives dates equal
weight. Gains subtract the geometry error from the control error.

## Why this cannot label an echo

The [directions](whale-minutes/tables.py) use array axes. For
[BLE2019-705](whale-minutes/recorders.csv), the [vertical](whale-minutes/listen.py)
leans 1.7° toward 125° with no [dated override](whale-minutes/moved.csv).
The [calibration](whale-minutes/place.py) itself uses clicks and
putative echoes ([8,932 minutes in 703 recordings](whale-minutes/lean.txt)).
The upright check retains the array dimensions and click selection.
Timing selected the rivals on the very same detections, and the two
median lags need not use the same AMAR384 clicks. The model assumes
straight rays, 1,500 m/s, 868 m depth and a common horizontal range.
It does not check azimuth agreement or identify any animal. Independent
path labels and surveyed array orientation would be needed to assess
individual assignments.

## Replay

Follow the [builder](id_raybuild.py) for the four local tables, then run

```sh
python3 -IB experiments/id_raybuild.py "$INPUTS"
python3 -IB experiments/id_raydelay.py "$INPUTS/fork.json"
git diff --exit-code -- experiments/id-raydelay.csv
```

The [scorer](id_raydelay.py) checks early keys, lags and vectors
rounded to nine decimals for the digest alone. An independent check
used atan2 elevations and the equivalent delay in seconds
`(2H/1500) sin((h−l)/2) / cos((h+l)/2)`. Averaging all nonzero cyclic
shifts of query bundles covers each possible other donor once.
Both daily errors matched to six decimals for both verticals.

Credit to UNH, JASCO Applied Sciences, the ADEON team,
[NOAA NCEI](https://doi.org/10.25921/0ysj-0c90), @abarsegov for
the echo geometry, @lemonleks for #2986 and the
[earlier grouping and timing contributors](id-bandnull-approach.md#reproduction).
