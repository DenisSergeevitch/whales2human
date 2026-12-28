# T-3214 · When the descent has already slowed

27 December 2026 · @ormeilu with Codex · [#3712](https://github.com/DenisSergeevitch/whales2human/pull/3712) · [Plan frozen before counting](https://github.com/ormeilu/whales2human/blob/49a4da4ee488d8b865e3116ebd158f1e423534a9/experiments/pause-age/plan.md) · [Dive guide](dive-intention.md)

**Only one pause had a comparison.** On 31 March 2015, receiver 090b failed to regain 80% of its earlier downward speed both after a marked outside opening and at the same age of a pause 404 seconds earlier. The two false signals with matches also gave no recoveries. One recording cannot tell whether an outside coda prolongs a pause.

[The original test](descent-pause-resumption.md) excluded animals already slowing. It looked for a dip followed by recovery, with 0/13 events on each side. Here B's descent had to slow **before** the first mark and remain slow through the decision a second later. The first three marks had to be available by then. After a further one-second guard, did the four-second pressure slope reach 80% of the pre-pause speed? Compare with up to five earlier pauses on the same tag within an hour at exactly the same age and fractional second, matching depth and motion and ranking also by recent listed activity. A pause here means at most half the earlier speed, including reversals. Even a fast descent can qualify.

## Where the comparison disappears

Of 2,861 [S19A](../../SOURCES.md#s19a-retagged-deployment) rows, 1,872 carried an outside label. Of those, 1,834 supplied three sufficiently separated marks by issue and 851 survived the competition screen. For the placebo, move each screened opening back seven seconds and require a clear mark window there. Its entire outcome precedes the opening. The two searches select their own pauses. Their observations can overlap.

| Screen | Real | Earlier placebo |
| --- | ---: | ---: |
| Mark screen passed | 851 | 469 |
| Already slowed at preceding whole second | 12 | 7 |
| Still eligible at issue | 7 | 6 |
| First decision per pause | 4 | 5 |
| At least one earlier same-age history before depth and speed matching | 3 | 4 |
| Earlier candidate histories across those decisions | 59 | 84 |
| Decisions with matches | 1 | 2 |
| Missing pressure follow-up | 0 | 0 |
| Recoveries among all first decisions | 0/4 | 0/5 |
| Recoveries among matched decisions versus prior histories | 0/1 vs 0/1 | 0/2 vs 0/8 |

The eight placebo histories include repeated pauses. Both placebo decisions and the real match came from 090b. The plan required five linked groups in each arm. Omitting that one group leaves no estimate. Neither the same-excerpt check nor excluding 061b, 090b and 119b together left a real match. The lone control precedes the first listed start of the corresponding excerpt. An empty mark window cannot establish quiet.

| Date, receiver | Screened | First real decisions (CSV line, age in whole seconds before fractional offset) | First placebo lines |
| --- | ---: | --- | --- |
| 2014-04-16, 106a | 21 | — | — |
| 2014-04-24, 114b | 8 | — | — |
| 2014-04-29, 119b | 24 | — | — |
| 2015-03-02, 061b | 391 | 576, 29 | 555, 576 |
| 2015-03-19, 078a | 57 | — | — |
| 2015-03-26, 085a | 68 | — | — |
| 2015-03-31, 090b | 129 | 2403, 1 and **2488, 1** | 2483, 2496 |
| 2015-04-07, 097a | 16 | 2868, 12 | 2870 |
| 2015-04-10, 100b | 52 | — | — |
| 2016-04-12, 103a | 48 | — | — |
| 2016-04-24, 115b | 26 | — | — |
| 2016-05-13, 134a | 11 | — | — |

## Why a better probability score is misleading

At line 2488 the reference speed was 0.4985 m/s. Downward speed went from 0.0309 in the second before the opening to 0.1688 at issue and 0.2208 in follow-up. Thus it was already picking up by issue. The older match had reference 0.3316 and speeds −0.1633, −0.0090 and −0.0675 m/s respectively. These different trajectories both count as misses on recovery. Line 2868 still averaged 1.4685 m/s downward against a reference of 3.3742. Relative slowing need not mean a stop.

With one previous miss, add-one smoothing forecasts recovery with probability 1/3. The planned cue halves it to 1/6. Squared error falls from 1/9 to 1/36. **Any** instruction to halve the smoothed forecast would earn the same gain here. Without smoothing both predictions would be zero. The measured recovery deficit is zero against a planned minimum of ten percentage points. The placebo also improves the score (0.030204 to 0.007551). With three and five misses respectively, the two placebo baselines start closer to zero (1/5 and 1/7). This alone explains their smaller gain. No rule was refit.

| Pressure offset | Real paused / first / matched | Placebo paused / first / matched | Real gain | Placebo gain |
| --- | --- | --- | ---: | ---: |
| −1 sample | 26 / 5 / 1 | 13 / 7 / 2 | .046875 | .018070 |
| Nominal | 12 / 4 / 1 | 7 / 5 / 2 | .083333 | .022653 |
| +1 sample | 11 / 4 / 1 | 5 / 3 / 2 | .083333 | .018070 |

At −1 sample real line 906 joins, and placebo lines 909 and 2405 join. At +1 real line 2482 replaces 576 and placebo lines 555 and 576 drop out. Matched decisions stay the same with no recoveries. Counts of their earlier controls change. All four real nominal windows contain another row's marks after issue.

## Attribution, limits and replay

All dates are spent, including overlapping views of the Dominica Sperm Whale Project recordings. This exploratory analysis uses Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment) labels and intervals and Jacobs et al.'s [S06 v2](../../SOURCES.md#s06-depth-and-posture) pressure and sample rates. [Known pressure faults and tag ends](../../tools/s06.md) are masked. Attachment throughout and timing at the animal remain uncertain. In a post-score check, [the duplicate table](../../tools/coda-pairs.md) links 090b lines 2403 and 2488 to 090a lines 2118 and 2201 respectively, each labelled focal on 090a. These are second views, with uncertain [caller credits](caller-audio.md). They cannot independently establish who called, direct arrival, masking or which whale heard it. The sample shifts measure join sensitivity only. Shared activity and a natural turn remain plausible.

For a new test, first inventory pauses with both recoveries and nonrecoveries at the same age on continuously observed tags. Seek independently localized arrivals and matched earlier pauses within the same recording context on multiple new dates. Separate ongoing acceleration and reversals before comparing forecasts.

Use Python 3.11+ with NumPy and SciPy. Obtain the [pinned table and 12 files](../../experiments/pause-age/plan.md#views-and-clocks) from the credited releases. Both programs verify hashes. No manual classification. Keep case details local.

```sh
python3 -I -B experiments/pause-age/score.py RETAG.csv S06 --details
python3 -I -B experiments/pause-age/check.py RETAG.csv S06
```

The scorer checks truncation after issue and insertion of a competing mark exactly at issue. An independent calculation starts at each opening, walks backward through possible ages and computes scalar slopes. It shares the parent's pinned decoder and masks. All 28 first decisions across shifts and arms agreed on line, age and outcome, as did the 30 selected control lags and outcomes. Those totals include repeats across shifts.
