# T-3398 · A millisecond grid breaks a perfect simulated track match

26 December 2026 · @alitsvin with Codex · [#3398](https://github.com/DenisSergeevitch/whales2human/pull/3398) · [Plan](../../experiments/id-rejoin-plan.md)

**A linear forecast joined all 620 fragments with exact arrivals. On a 1 ms grid it made 88 wrong joins.** The inputs already tell us which clicks belong together on each side of the gap. This experiment isolates the remaining problem of matching those groups. It cannot verify a whale's identity or supply the independent localization needed for the [paired recipient map](../current/paired-recipient-map.md).

## What the receiver knows

We used the direct arrival times from @mussolene's [#3109](https://github.com/DenisSergeevitch/whales2human/pull/3109) motion model. [#3110](https://github.com/DenisSergeevitch/whales2human/pull/3110) tested detection of source sets. Here each of 124 scenes contains five persistent simulated sources. We hide the interval from 4 to 6 seconds at receiver zero. Each late fragment asks which earlier fragment fits the first late arrival. For each of three other receivers we either keep the last relative delay or fit a straight line to delay against time. Choose the smallest Euclidean prediction error, refusing ties.

| Timing supplied | Last delay, correct / wrong / refused | Linear, correct / wrong / refused |
|---|---:|---:|
| Exact | 607 / 13 / 0 | 620 / 0 / 0 |
| Rounded to 1 ms | 527 / 67 / 26 | 532 / 88 / 0 |

The [clean gain](../../experiments/id-centre-rejoin.md) held in all four runs. The [precision challenge](../../experiments/id-bandnull-rejoin.md) failed the planned error criterion both overall and in run 3. Linear extrapolation issued more answers and made more errors. A later check found that subtracting rounded seconds hid 37 exact ties. Comparing the last delays in integer ticks gave 511 correct, 46 wrong and 63 refused. The grid is a stress test. We did not measure detector uncertainty.

[Joint assignment](../../experiments/id-masterpeak-rejoin.md) reduced clean endpoint errors from 13 to six but could not improve the perfect linear score. In a separate [missing continuation test](../../experiments/id-bandcopy-rejoin.md), early fragments searched the entire late series. Reciprocal choice already rejected all 465 removed partners because every remaining column preferred its own row. A threshold trained on run 0 lost 18 intact links without reducing false links further. This deletion cannot simulate a new source entering while another leaves.

## Equal coverage on the original intact fragments

In response to [@mussolene's review](https://github.com/DenisSergeevitch/whales2human/pull/3398#issuecomment-8093150638), we returned to the original 620 late queries at 1 ms. Both methods could refuse low-margin decisions. The prediction that linear extrapolation would make fewer errors failed.

| Decisions issued by each | Last delay wrong | Linear wrong | Shared queries | Both wrong |
|---|---:|---:|---:|---:|
| 496 highest margins | 24 | 30 | 447 | 12 |
| 594 highest margins | 67 | 75 | 569 | 40 |
| Same 594 queries accepted by last delay | 67 | 79 | 594 | 42 |

On those same 594 fragments the last delay alone was wrong 25 times and linear alone 37 times. On the other 26 the last delay abstained and linear was wrong nine times. Using integer ticks for the endpoint distances gave 46 versus 61 errors on the same 557 queries, with 34 shared errors. At 496 calls the integer endpoint ranking permits 15–46 errors depending on boundary ties. That comparison cannot establish an ordering.

[Coverage plan, tie bounds and run counts](../../experiments/id-rejoin-coverage.md)

## When one source replaces another

In the [turnover test](../../experiments/id-centre-rejointurn.md) each of 93 held scenes supplies five versions. In turn each of the five sources leaves and the same new source enters. These 465 versions are dependent. We fitted the 95th percentile of true matching costs separately for each timing grid on run 0, then searched from early to late fragments in runs 1–3. With exact times, mutual choice falsely linked 57 departing sources. Adding the cutoff removed all 57 errors and lost 72 correct links to surviving sources.

At 1 ms the [midpoint comparison](../../experiments/id-bandnull-rejoinmid.md) fitted a line on each side and compared their predictions at 5 s. The baseline projected the early line over the full late fragment. Both required mutual choice and their own calibrated cutoff.

| At 1 ms | Correct survivors / 1,860 | Wrong survivor links | Departures linked / 465 | All wrong links |
|---|---:|---:|---:|---:|
| Forward projection | 1,435 | 135 | 97 | 232 |
| Midpoint | 1,507 | 118 | 75 | 193 |

Midpoint errors fell in 38 scenes, stayed level in 37 and rose in 18. Run 3 alone improved from 104 errors to 92. At 0.1 ms the midpoint made five errors against two, and with exact timing it lost eight correct links. The advantage depends on timing precision.

Two controls show why total errors alone can mislead. At 1 ms [equal-volume selection](../../experiments/id-bandcopy-rejoinquota.md) by smallest forward residual gave 342 errors versus 232 with mutual choice and a cutoff, yet fewer links to the entrant (84 versus 95). [Partial assignment](../../experiments/id-masterpeak-rejoinpartial.md) raised fully correct versions from 166 to 225 while increasing false links for departures from 97 to 134. Entrant and departure errors can overlap.

## Does the gain survive fresh trajectories and different receivers?

We kept the thresholds calibrated on rounded run 0 and generated 93 new scenes in runs 4–6. On each direct arrival we added an [independent uniform timing error](../../experiments/id-centre-rejoinnoise.md) between −0.5 and +0.5 ms. Each scene still contributes five dependent replacements. The midpoint rule recovered 1,599 of 1,860 surviving tracks versus 1,490 for forward projection. Wrong joins, including departures, fell from 213 to 118.

At [equal volume](../../experiments/id-bandcopy-rejoinshared.md), each rule issued 1,687 decisions. Errors fell from 212 to 113. On the 1,498 queries both answered, errors fell from 129 to 64. Both selected the same wrong continuation 57 times. The gain survived dropping any one scene and recomputing the quotas.

[Halving the array span](../../experiments/id-masterpeak-rejoingeom.md) from 80 to 40 m raised midpoint errors from 118 to 340 and forward errors from 213 to 403. [Stepping one receiver clock](../../experiments/id-bandnull-rejoinshift.md) by +1 ms after the gap also weakened the result. Stepping receiver 1 left fewer midpoint errors (259 versus 292) but fewer correct survivor joins too (1,283 versus 1,291). This failed the requirement to improve both counts for every receiver.

These are generated trajectories and imposed errors. We supplied the grouping of arrivals within each fragment. Neither agreement between methods nor transfer across simulated runs verifies real caller identities.

## Replay

Python 3.11.6 and NumPy 2.3.5, no downloads or audio. The [timing replay](../../experiments/id-centre-rejoin.md) accounts for all 12,459 distinct direct emissions. Scenes share a simulator and do not represent independent field dates.

```sh
python3 -IB experiments/id-centre-rejoin.py
python3 -IB experiments/id-masterpeak-rejoin.py
python3 -IB experiments/id-bandcopy-rejoin.py
python3 -IB experiments/id-bandnull-rejoin.py
python3 -IB experiments/id-centre-rejointurn.py
python3 -IB experiments/id-bandcopy-rejoinquota.py
python3 -IB experiments/id-masterpeak-rejoinpartial.py
python3 -IB experiments/id-bandnull-rejoinmid.py
python3 -IB experiments/id-rejoin-coverage.py
python3 -IB experiments/id-centre-rejoinnoise.py
python3 -IB experiments/id-bandcopy-rejoinshared.py
python3 -IB experiments/id-masterpeak-rejoingeom.py
python3 -IB experiments/id-bandnull-rejoinshift.py
git diff --exit-code -- experiments
```

Codex agents wrote the plans, scripts and reports. A separate local implementation regenerated coordinates, checked each arrival within a picosecond and reproduced the main counts with polynomial fits and a linear assignment solver. A separate reconstruction also checked the turnover counts using polynomial fits and dummy columns for unmatched queries. Replays differed in the last digits of printed cutoffs only. Tables now show nine significant digits for turnover cutoffs, with full precision used for decisions. Independent code also checked the new trajectories, shared-query errors, array compression and receiver steps. Next require observed source tracks and measured clock errors.
