# Pacific rhythm agreement across dates

[Interpretation](../../theories/current/pac-lag.md) · [Plan](plan.md) · [Frozen revision](https://github.com/alitsvin/whales2human/blob/114dd82c37e80ac74ebd737085546754fca2b8a8/experiments/pac-lag/plan.md)

Use Python 3.8+ from the repository root with the original [Pacific catalogue, OSF v2](../../SOURCES.md#s02-pacific-codas) by Hersh, Gero, Rendell, Cantor, Weilgart and colleagues. The script checks the digest. Separate licence unclear. No source rows distributed.

```sh
python3 -I experiments/pac-lag/score.py /path/to/pacific_coda_data.csv
```

Of 24,237 calls, 24,200 had resolved dates and 21,568 qualified for linking. There were 6,431 five-click calls in eligible clans. One missed the remaining screen. No repeated ID survived into the duplicate-vector screen, which removed four calls. Of 6,426 retained calls, 4,836 were on 77 qualifying dates across 11 strata. Of those dates, 64 supported both bands. All 13 others could serve only as comparison dates. Nine connected blocks passed the minimum of eight.

The script prints each stratum's counts and both band scores, difference and leave-one-out estimate per block as proportions. These are averages of probabilities, so 4,836 is not the denominator of either rate.

| Block | Dates | Anchors | Near % | Far % | Gap in points | Gap without block |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CHL_N 2000 | 8 | 5 | 28.39 | 24.53 | +3.86 | +2.44 |
| GAL 1985 | 14 | 14 | 42.84 | 41.89 | +0.95 | +2.80 |
| GAL 1987 | 21 | 17 | 45.73 | 43.97 | +1.76 | +2.70 |
| GAL 1995 | 6 | 6 | 40.95 | 37.71 | +3.25 | +2.51 |
| GAL 1999 | 9 | 7 | 22.00 | 20.87 | +1.13 | +2.78 |
| GAL 2014 | 7 | 6 | 32.25 | 15.06 | +17.19 | +0.77 |
| JPN_Ku 2007 | 5 | 5 | 33.38 | 35.93 | −2.55 | +3.24 |
| PNG 2001 | 3 | 2 | 66.16 | 62.97 | +3.20 | +2.52 |
| TON 2003 | 4 | 2 | 14.41 | 19.84 | −5.43 | +3.60 |

Whole-date shuffles matched or exceeded +2.5944 points in 928 of 5,000 draws (corrected tail 0.18576). The block bootstrap interval spans −0.732 to +6.821 points. Shuffling assumes exchangeable dates within each stratum and cannot control a seasonal trend. A separate Codex agent independently implemented the frozen plan from S02 and reproduced the roster, block effects, sensitivity signs, interval and tail. The first implementation finished locally before the draft opened. No scoring rule changed.
