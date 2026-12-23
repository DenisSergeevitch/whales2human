# T-1553 · Reproduce the speed forecast

[Result](../../theories/failed/buzz-speed-change.md) · [First plan](plan.md)
· [Additional checks](checks.md) · [PR #1553](https://github.com/DenisSergeevitch/whales2human/pull/1553)

Download [Data Sheet 1](https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1)
from [Isojunno and Miller (2018), S101B](../../SOURCES.md#s101b-buzz-tables)
outside the checkout. Use Python 3.11+ with NumPy (tested on 3.13.14
and 2.4.6). Run from the repository root with the ZIP path in `$archive`.

```sh
python3 -I experiments/buzz-speed-change/score.py "$archive"
python3 -I experiments/buzz-speed-change/score.py "$archive" --rows |
  python3 -I experiments/buzz-speed-change/recount.py "$archive"
```

Both scripts check the [archive hash](plan.md#groups-and-timing) before
reading only `IsojunnoMiller_2018_btab.csv` and `IsojunnoMiller_2018_ltab.csv`.
No manual event selection. The first `omit_186` line gives the primary
comparison, .015141549 → .015360407. Expect `Retire the update`.
Use `--rows` alone for every skipped mark, missing target and scored
prediction with both squared errors. Low/high in selection uses Q < 1
versus Q ≥ 1. Up/down at prediction uses the training mean instead.

Codex developed the forecast. A second Codex agent worked from the plan
without reading the scorer. Its decimal-time scan and augmented least
squares matched all 429 scored pairs, targets, Q values and three
forecasts within 1e−9. The included [recount](recount.py) adapts that
calculation to check the stream, including 70 incomplete forecasts.
It also computes the missing-outcome bound by completing the square.
Expect 225, 86 and 118 matches, with 55, 1 and 14 lost. This checks
the same observations. The rotation and sensitivity summaries are
printed by [score.py](score.py).

## Recording audit

All groups are exploratory. Each is a test fold once and training in
the other two folds. Times in the [plan](plan.md#groups-and-timing)
give the common intervals across midnight. Other views, including
[S243C](../../SOURCES.md#s243c-individual-buzz-clicks),
[S148M](../../SOURCES.md#s148m-norwegian-minute-records) and
[S299R](../../SOURCES.md#s299r-regular-search-trains), add no cases.
Use the corrected [#119](../../theories/failed/buzz-peaks.md#which-buzzes-were-actually-in-the-past)
recording origins from [#148](../../SOURCES.md#s101c-clock-comparison).
For the common window use [#236](../mid-buzz-plan.md), based on
[S95T](../../SOURCES.md#s95t-norway-deployment-clocks) and
[S101T](../../SOURCES.md#s101t-paired-tag-times). The 2005 clock labels
shift together by −2 hours. The 2017 recording origins differ from
printed attachment labels by −282, 0, 0 and +5 seconds respectively.

| Deployment | B tag | B scored | Wins | Context MSE | Order MSE |
| --- | --- | ---: | ---: | ---: | ---: |
| 2005-07-18 | sw05_199a | 37 | 12 | .013298 | .013707 |
| same | sw05_199b | 83 | 35 | .008858 | .008957 |
| same | sw05_199c | 105 | 38 | .026564 | .027204 |
| 2017-07-01 | sw17_182a | 47 | 24 | .012648 | .012732 |
| same | sw17_182b | 39 | 22 | .015438 | .015464 |
| 2017-07-05 | sw17_186a | 41 | 21 | .010825 | .010787 |
| same | sw17_186b | 77 | 28 | .008039 | .008691 |

First exclusion per B. Short includes incomplete or unusable prefixes.
No latest-onset ties. Count lost follow-up after deciding.

| Group | Marks | Outside | Short B | No A in window | Short A | Issued | Lost | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 | 586 | 107 | 25 | 160 | 14 | 280 | 55 | 225 |
| 182 | 230 | 64 | 20 | 59 | 0 | 87 | 1 | 86 |
| 186 | 466 | 63 | 93 | 170 | 8 | 132 | 14 | 118 |

Distinct scored A prefixes used 872, 336 and 424 bins, respectively
12,111, 5,994 and 5,231 detections at half the summed rates.
81, 25 and 31 buzzes served in both roles. Repeated uses, detections
and bins are dependent. No absent mark counts as silence.

## Source and timing limits

The [study team](https://doi.org/10.3389/fevo.2018.00200) listened
to tag audio and checked spectrograms to mark buzzes, then detected
clicks automatically. We use their assignments to separate wearers.
We cannot verify individual clicks, direct paths, clipping, masking,
echoes, filter delays or continued attachment from these two tables.
The article describes 5 Hz depth data and a 256-point acoustic filter.
The tables supply half-second averages, without raw waveform clocks
or measured drift. Millisecond rounding serves only to join the bins.
The team's boundaries can use later clicks. Hiding later bins and
marks and truncating ends at issue changed zero decisions given the
published prefixes.

The minimum time from A bin eight to B onset was 85.99, 89.49 and
86.39 seconds. A hypothetical 65 km direct path at 1.4 km/s takes
46.4 s. Neither range nor arrival at those events is established.
Four, zero and one cross-tag starts in the full mark lists were within
one second. None also ended within one second. After dropping scored
uses of either mark in those pairs, order still lost on 208, 86 and
114 cases respectively. Moving the common edges inward five minutes
retained 225, 86 and 115 cases and left the direction unchanged.

## Challenges to the rule

Positive percentages below would favor order. Rebuilding shifts all
other-tag marks relative to each B, reselects and refits. Other subsets
retain the original forecasts. The rotations preserve the sender and
reuse of each mark but may mix different phases of a dive.

| Saving vs context | 199 | 182 | 186 |
| --- | ---: | ---: | ---: |
| Nominal | −2.36% | −0.39% | −3.26% |
| First scored use per A | −2.31% | −0.14% | −6.88% |
| Every predictor bin passes the source quality flag | −2.27% (90) | +0.53% (42) | −0.80% (11) |
| Shift −15 s | −2.22% (224) | +0.09% (88) | −3.95% (118) |
| Shift +15 s | −2.53% (223) | +0.08% (84) | −4.05% (119) |
| Refit without 186 after scoring | −0.66% | −0.38% | — |

The shifts removed/added 32/31, 3/5, 13/13 pairs at −15 s and
34/32, 6/4, 12/13 at +15 s. These are stresses, not clock bounds.
Dropping one A at a time left context minus order MSE between
−.000398 and −.000316 on 199, −.000097 and +.000012 on 182,
and −.000400 and −.000225 on 186. The small loss on 182 can reverse.
Omitting any one group's scores left a loss of 1.45–2.69% across the
other two. These are sensitivity ranges. Three groups cannot yield
precise population uncertainty.

Predicting zero change scored .036013 on the deciding groups.
Repeating the preceding absolute change scored .016818. On 186 alone,
repetition won at .005903. For the hindsight check let d be context
times centered Q. The gain for weight k is the weighted mean of
2k × d × (target − context) − k² × d². Maximizing this quadratic
on [0, 0.5] gives zero gain for each group.

Only one deciding case reached Q ≥ 1. Relative to training means
.2955, .2493 and .1949, the upward forecasts lost 2/24, 0/20 and
8/81 to missing follow-up, downward forecasts 53/256, 1/67 and 6/51.
Prior absolute one-second speed differences averaged .079 vs .105,
.119 vs .095 and .072 vs .086 m/s for upward vs downward updates
among scored cases. B could already be changing speed. The post-score
[best possible margins](checks.md) for a 2% gain were −.000476,
−.000332 and −.000258 (m/s)². Even the best completions miss.
