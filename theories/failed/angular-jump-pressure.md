# T-2042 · Short angular jumps near calls and record edges

**Angular jumps cluster near annotated calls. The planned joint angular and pressure screen remains inconclusive.** In the primary within-tag comparison, the date-balanced excess of one-second windows containing a joint angular and pressure outlier was **+0.01074** at annotated S19A starts versus four matched non-call moments. It remained positive when any one date was left out and at all four fixed timing shifts. The joint contrast was **positive on seven dates, negative on none and zero on four**. On those four dates neither calls nor controls had any joint outlier. The plan requires positive contrasts on at least eight of all 11 dates. It does not discard empty dates.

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

Overall, joint windows occurred **25/2,702 (0.925%)** at calls and **5/10,808 (0.046%)** at controls. Windows with an angular outlier were **379/2,702 (14.0%)** versus **293/10,808 (2.71%)**; windows with a pressure outlier were **88/2,702 (3.26%)** versus **176/10,808 (1.63%)**. The date-balanced joint difference was +0.01074; leave-one-date values ranged from +0.00693 to +0.01182. Shifting the same pairs by −0.5, −0.1, +0.1 and +0.5 seconds gave +0.01291, +0.01076, +0.01066 and +0.00590. Removing the three tags with a known first-axis sign error gave +0.00928. Angular and pressure counts include joint windows. For the angular indicator alone, ten dates had a positive contrast, none had a negative contrast and one had no angular outlier in either arm.

The main comparison scored 2,702 starts on 19 tags and 11 dates. `sw16_133aprh10.mat` was excluded for its known clock issue; the only 12.5 Hz file, `sw16_134aprh13.mat`, was descriptive-only. On 115b, 2 of 45 rows were too close to a file edge and the other 43 lacked four eligible controls. No scored start was dropped for nonfinite target or history samples. S19A's numeric and Hebrew date spellings were normalized before grouping.

## How close to the call? Post-review check, 23 December 2026

Following the [independent timing check](https://github.com/DenisSergeevitch/whales2human/pull/2042#issuecomment-7994520510), we kept the original 2,702 starts and moved just the one-second event window. We averaged the angular indicator within tag, then within date, then over dates. The percentages differ from the pooled event rate above because the weights differ.

| Window start relative to the call (s) | −3 | −2 | −1 | 0 | +1 | +2 | +3 | +4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Angular outlier | 4.62% | 2.48% | 9.85% | 12.91% | 3.78% | 2.69% | 7.63% | 9.29% |

On 10 of 11 dates the rate at zero exceeded the mean at −3, −2, +2 and +3 s. This local peak ties the angular signal to the annotated start within about one second. The rise farther away could reflect neighboring calls. We did not test that explanation.

Overlapping windows can count the same disturbance more than once. The 25 joint-positive call windows include 79 distinct tag-by-time bins. Joining windows that share a joint-positive bin, including transitive links, leaves 20 groups. The external check reports 21 separate outliers. A group of linked windows and a physical disturbance need not coincide. Neither count establishes independent events. The scorer reports these diagnostics under `post_review`.

### Acceleration also changes before the first listed click

We independently reproduced the [reviewer's correction](https://github.com/DenisSergeevitch/whales2human/pull/2042#issuecomment-7995365736) with the pinned inputs. This separate, post-score diagnostic measures the size of the change in acceleration between adjacent samples. It uses previously examined recordings and does not change the seven positive dates in the joint screen.

| Lag from annotated start (s) | −1.0 | −0.6 | −0.2 | 0 | +0.2 | +0.6 | +1.0 | +1.4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Relative to baseline, 1,350 starts on 19 tags | 1.06 | 1.22 | 1.43 | 1.55 | 1.62 | 1.52 | 1.37 | 1.24 |
| Excluding sw133a, 1,320 starts on 18 tags | 1.05 | 1.19 | 1.40 | 1.51 | 1.58 | 1.47 | 1.34 | 1.23 |

To reproduce the first row, follow the [timing program](https://github.com/sergey-nechaev/whales2human/blob/a54d982341909fde3a6028be99abe3321d4620ed/recounts/call-shake-timing.py) on the pinned `*prh10.mat` files. Count distinct S19A start/end pairs with at least two clicks, keeping tags with at least 15 such pairs. Require a gap of more than 3.2 s since every earlier listed call ended and over 40 samples of margin on each side. At each lag from `floor(10 × TsTo)`, take `log(‖A[i+1] − A[i]‖ + 10⁻⁶)` and subtract its mean from −3.0 to −1.6 s inclusive for that call. Average first within tag and then equally across tags, and exponentiate. The second row drops sw133a because of its known clock issue, as in the main screen. Both rows omit the separate `prh13` file.

## What this can and cannot establish

The rise before the first listed click persists without sw133a. With aligned clocks and no temporal spreading, vibration from the marked clicks alone cannot explain that earlier rise. Filtering, clock offsets, earlier unmarked clicks and real movement around calling remain possible. See [#1493](https://github.com/DenisSergeevitch/whales2human/pull/1493) and [#1671](https://github.com/DenisSergeevitch/whales2human/pull/1671) for related checks. Timing alone cannot identify the caller or distinguish among these mechanisms. Near file edges, boundary processing may also contribute. The pooled pressure rate was higher at calls than at controls (3.26% versus 1.63%).

**Practical check.** For a turn analysis at 10 Hz, repeat the analysis after excluding windows that overlap roughly 0.8 s on either side of the annotated start. Report how the result changes. The interval is a sensitivity check and does not estimate the duration of interference.

There is no independent calibrated orientation or pressure reference and no raw sensor diagnostic stream. These processed S06 traces cannot establish absolute accuracy, calibration drift, or altered measurement precision. The 22 S06 profiles are reused, the S19A table's separate terms are unclear, and no raw rows or traces are included. S06 v2 is Jacobs et al. (2024), CC BY 4.0; S19A is Assayag et al.'s retagged Dominica table.

**Reproduce** from the repository root with CPython 3.11+, NumPy and SciPy. Place the pinned files outside the checkout as `DATA/S06/*.mat` and `DATA/S19A/retagged.csv`.

```sh
python3 -I experiments/angular_jump_pressure.py DATA
python3 -I experiments/angular_jump_pressure_check.py DATA
```

The first program verifies all input hashes and emits all matched event/control scores. The second uses an independent quaternion calculation and independently rebuilds the matched dates and contrasts. Both returned **2,702** matching events, the same control samples, all 11 date contrasts and the same +0.010742 primary score.

Owner @SeiOkami with Codex · exploratory, reused dates · [plan](../../experiments/angular-jump-pressure-plan.md) · [T-2042](https://github.com/DenisSergeevitch/whales2human/pull/2042) · sources [S06](../../SOURCES.md#s06-depth-and-posture), [S19A](../../SOURCES.md#s19a-retagged-deployment).
