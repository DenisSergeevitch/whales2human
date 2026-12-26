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

## Replay

Python 3.11.6 and NumPy 2.3.5, no downloads or audio. The [timing replay](../../experiments/id-centre-rejoin.md) accounts for all 12,459 distinct direct emissions. Scenes share a simulator and do not represent independent field dates.

```sh
python3 -IB experiments/id-centre-rejoin.py
python3 -IB experiments/id-masterpeak-rejoin.py
python3 -IB experiments/id-bandcopy-rejoin.py
python3 -IB experiments/id-bandnull-rejoin.py
git diff --exit-code -- experiments
```

Codex agents wrote the plans, scripts and reports. A separate local implementation regenerated coordinates, checked each arrival within a picosecond and reproduced the main counts with polynomial fits and a linear assignment solver. Next test an entrant replacing a departing source under timing uncertainty before considering field application.
