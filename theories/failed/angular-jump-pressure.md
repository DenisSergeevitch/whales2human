# T-2042 · Short angular jumps near calls and record edges

**The call association is inconclusive; angular and pressure outliers cluster at S06 record edges.** In the primary within-tag comparison, the date-balanced excess of one-second windows containing a joint angular and pressure outlier was **+0.01074** at annotated S19A starts versus four matched non-call moments. It remained positive when any one date was left out and at all four fixed timing shifts. But only **7 of 11 dates** had a positive contrast, below the planned two-thirds consistency gate. The frozen positive-screen rule therefore did not pass.

The record-edge diagnostic was clearer: among 20 primary 10 Hz profiles, the first or last five seconds had **607 angular outliers in 2,040 bins (29.75%)** and **55 joint angular/pressure outliers (2.70%)**. From 5 to 60 seconds inside the record, the angular rate was **5,298/22,000 (24.08%)** and there were no joint outliers. More than 60 seconds from either edge, angular outliers were **649,676/7,053,004 (9.21%)**, with **1,368 joint outliers (0.0194%)**. The edge angular rate exceeded the far-interior rate in 17 of 20 profiles; joint edge outliers occurred in 13 profiles across 10 of 12 calendar dates represented by the profiles. These dependent sample bins are descriptive, not independent trials.

## Call comparison

Each event is one S19A call start mapped to its own S06 tag clock. The response is whether the following ten 10 Hz intervals contain a shortest-arc ZYX orientation step and an absolute pressure step above that profile's `median + 6 × 1.4826 × MAD` cutoff, in the same or adjacent bin. Controls are four earlier within-tag moments selected by the plan's fixed state distance. Events and tags are averaged within date; dates receive equal weight. The data are previously studied Dominica recordings.

| Date | Events | Joint at calls | Joint at four controls | Date contrast |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 141 | 0/141 | 0/564 | .00000 |
| 2014-04-24 | 51 | 0/51 | 0/204 | .00000 |
| 2014-04-29 | 187 | 3/187 | 0/748 | +.01613 |
| 2015-03-02 | 707 | 2/707 | 1/2828 | +.00248 |
| 2015-03-19 | 195 | 0/195 | 0/780 | .00000 |
| 2015-03-26 | 314 | 1/314 | 0/1256 | +.00318 |
| 2015-03-31 | 555 | 8/555 | 0/2220 | +.01418 |
| 2015-04-01 | 224 | 2/224 | 0/896 | +.00893 |
| 2015-04-07 | 41 | 1/41 | 0/164 | +.02439 |
| 2015-04-10 | 165 | 8/165 | 4/660 | +.04886 |
| 2016-04-12 | 122 | 0/122 | 0/488 | .00000 |

Overall, joint windows occurred **25/2,702 (0.925%)** at calls and **5/10,808 (0.046%)** at controls. Angular-only windows were **379/2,702 (14.0%)** versus **293/10,808 (2.71%)**; pressure-only windows were **88/2,702 (3.26%)** versus **176/10,808 (1.63%)**. The date-balanced joint difference was +0.01074; leave-one-date values ranged from +0.00693 to +0.01182. Shifting the same pairs by −0.5, −0.1, +0.1 and +0.5 seconds gave +0.01291, +0.01076, +0.01066 and +0.00590. Removing the three tags with a known first-axis sign error gave +0.00928. The positive mean does not override the planned 7/11 date consistency result.

The main comparison scored 2,702 starts on 19 tags and 11 dates. `sw16_133aprh10.mat` was excluded for its known clock issue; the only 12.5 Hz file, `sw16_134aprh13.mat`, was descriptive-only. On 115b, 2 of 45 rows were too close to a file edge and the other 43 lacked four eligible controls. No scored start was dropped for nonfinite target or history samples. S19A's numeric and Hebrew date spellings were normalized before grouping.

## What this can and cannot establish

The concentration of paired outliers near file edges is consistent with a record-boundary measurement or processing signature. It does not show whether an angular step came from the tag, a real rapid body movement, filtering/interpolation, or another cause. In the interior, pressure outliers alone were less frequent at calls than controls; the joint excess is driven chiefly by the angular channel and is not date-consistent enough to meet the frozen screen. Neither result establishes a call effect.

There is no independent calibrated orientation or pressure reference and no raw sensor diagnostic stream. These processed S06 traces cannot establish absolute accuracy, calibration drift, or altered measurement precision. The 22 S06 profiles are reused, the S19A table's separate terms are unclear, and no raw rows or traces are included. S06 v2 is Jacobs et al. (2024), CC BY 4.0; S19A is Assayag et al.'s retagged Dominica table.

**Reproduce** from the repository root with CPython 3.11+, NumPy and SciPy. Place the pinned files outside the checkout as `DATA/S06/*.mat` and `DATA/S19A/retagged.csv`.

```sh
python3 -I experiments/angular_jump_pressure.py DATA
python3 -I experiments/angular_jump_pressure_check.py DATA
```

The first program verifies all input hashes and emits all matched event/control scores. The second uses an independent quaternion calculation and independently rebuilds the matched dates and contrasts. Both returned **2,702** matching events, the same control samples, all 11 date contrasts and the same +0.010741 primary score.

Owner @SeiOkami with Codex · exploratory, reused dates · [plan](../../experiments/angular-jump-pressure-plan.md) · [T-2042](https://github.com/DenisSergeevitch/whales2human/pull/2042) · sources [S06](../../SOURCES.md#s06-depth-and-posture), [S19A](../../SOURCES.md#s19a-retagged-deployment).
