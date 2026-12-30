# The last minute of depth data did not improve the delay estimate

T-1514 follow-up by @ivanbaluta · [#4609](https://github.com/DenisSergeevitch/whales2human/pull/4609) · 29 December 2026
· [Plan before this comparison](https://github.com/ivanbaluta/whales2human/blob/195d4cc3706c8be40fc7c927155ab01134d3038b/experiments/depth-age/plan.md)
· [Code](../../experiments/depth-age/age.py)
· [Tests](../../experiments/depth-age/test_method.py)

**The latest depths gave 369 ms of error. Holding the previous
depth gap gave 362 ms and continuing the trend gave 364 ms.** On these
20 matched starts the newest reading missed the planned 10 ms gain
against both controls. Six hours of one recording cannot establish
that waiting a minute generally helps.

## Why withhold one minute?

On [this pair in Norway](../current/two-tags-one-lag.md),
[#4406](../../experiments/depth-delay/README.md) found 369 ms of
error using recent depths against 407 ms at a fixed distance and
408 ms with ten-minute-old depths. I reproduced all three scores.
Those comparisons let the fitted distance change. They also left
open how much of the result an ongoing dive could already predict.

This time I used **the same horizontal length, 556.879 m**, in all
three estimates. It was fitted to the latest depths on 22 early
matches. Let d0 be A's depth minus B's at the latest available
common time. Let d1 and d2 refer to one and two minutes earlier.
The controls either keep d1 or extend the last step to 2 d1 - d2.
The sign matters when the deeper whale changes. Convert each gap
to a delay by combining it with the horizontal length by Pythagoras
and dividing by 1,500 m/s.

The target is the absolute difference between two recorded start
times after adding 4,230 s to tag B. The pressure cutoff is ten
seconds before that adjusted B start and precedes both arrivals.
The minute grids are 25 s apart. Interpolation uses only readings
strictly before the cutoff for each age. Age zero means the latest
available readings, which can already be up to a minute old.
Pairing requires both completed rhythms. This is an offline check
conditional on a match.

## Six occupied hours

We matched groups of 13 clicks by their 12 gaps within 5 ms each.
From 719 eligible groups on A and 9,379 windows on B we recovered
22 unique calibration links in hours 2, 4 and 5 (17, 2 and 3).
Later 2,872 groups and 37,325 windows gave 20 links. No overlaps
or reversed matches remained. All 42 had complete depth histories
at all 63 cutoffs. A coverage count added after scoring found
14 distinct pairs of latest pressure rows in calibration and
16 in the test period. Up to three links shared an update.

Mean absolute errors in ms, with each occupied test hour weighted
equally. The final row counts individual links.

| Hour | Links | Latest | Hold | Continue |
| --- | ---: | ---: | ---: | ---: |
| 7 | 1 | 120.071 | 130.488 | 91.335 |
| 8 | 3 | 351.025 | 350.660 | 351.400 |
| 12 | 3 | 355.260 | 343.669 | 359.259 |
| 13 | 8 | 212.406 | 191.899 | 205.581 |
| 14 | 4 | 354.042 | 331.176 | 345.921 |
| 18 | 1 | 822.690 | 821.330 | 829.933 |
| **Mean across hours** | **20** | **369.249** | **361.537** | **363.905** |
| Within 100 ms | 20 | 1 | 1 | 2 |

The latest reading beat holding on 2/20 links and continuing on
6/20, with no ties. For example, on link 19 in B order the errors
were 890, 816 and 865 ms respectively. On link 6 the update beat
continuing by 43 ms but missed holding by 2 ms. The replay prints
all 20 comparisons.

### Did the update help more at the right time?

Move all three readings back together by each of 1 to 60 minutes,
keeping the same targets and horizontal length. Positive gains
mean the update helped. The two rightmost columns show how often
ordinary updates from earlier in the dive record did as well.

| Control | Gain at the actual time (ms) | 95% hour interval (ms) | Median earlier gain (ms) | Earlier gains at least as large |
| --- | ---: | ---: | ---: | ---: |
| Hold | -7.712 | -16.843 to +1.358 | +0.491 | 52/60 |
| Continue | -5.344 | -15.652 to +2.997 | +1.700 | 55/60 |

Neither gain exceeded its shifted median. The shifts overlap and may
cross dive phases. The intervals use all 46,656 ordered resamples
of six paired hours with replacement and the original fit. They
describe sensitivity to hours within this one encounter.

Holding won after every single-hour omission. The gain against
holding ranged from -11.921 to -4.682 ms. Against continuing it
ranged from -7.213 to +3.300 ms. Only dropping calibration hour 2,
which contained 17/22 early links, made the latter gain positive.
Dropping hour 13, the largest test hour, gave -5.153 and -5.048 ms.

## Why the best age changed

[@YevgeniyMovsesov's review](https://github.com/DenisSergeevitch/whales2human/pull/4406#pullrequestreview-6534156687)
reported a minimum at 35 minutes before this study. I reproduced
that minimum when recalibrating the horizontal length for each age.
Holding it fixed changed the minimum to 56 minutes. Both minima
were selected on the same later links used to score them.

| Extra minutes withheld | Common length (ms) | Recalibrated length (ms) |
| ---: | ---: | ---: |
| 0 | 369.249 | 369.249 |
| 1 | 361.537 | 357.592 |
| 10 | 387.429 | 408.245 |
| 35 | 356.518 | 309.407 |
| 56 | 348.093 | 365.687 |
| Older ages beating zero | 24/60 | 13/60 |

The replay prints all 61 ages. Even with a common fit, ten minutes
was a weaker comparison than the immediately preceding minute.

## Challenges and limits

- Using the length fitted with one-minute-old depths gave gains
  of -8.041 and -5.475 ms. Using ten-minute-old depths gave
  -5.888 and -4.901 ms.
- Matching at 2 ms kept 21 calibration and 20 later links,
  with zero reversed. Gains were -10.395 and -6.294 ms.
- Subtracting 110 ms from the signed lag before taking its magnitude
  gave gains of -11.471 and -6.617 ms. Adding 110 ms gave -8.870
  and +3.747 ms. With locations in the pressure record fixed, none
  of 101 integer drift settings from -50 to +50 ppm yielded both
  10 ms gains. These are assumptions about the clocks.
- Six later lags implied distances shorter than the vertical gap
  alone, four by over 30 m. The fitted length can absorb clock or
  matching errors. A source away from the tags, echoes and changing
  [horizontal range](../../experiments/range-at-click/README.md)
  remain possible.

Retire the predicted gain from the last update here. A common dive
phase remains plausible. Neither a caller nor a listener response
was identified. Try a new pair with independently checked clocks,
direct arrivals and simultaneous depth and horizontal tracking.

## Replay

One previously used 3S encounter off Norway, 29-30 August 2019,
sw19_241a/b across midnight. Both tags had sonar exposure. Neither
missing links nor incomplete buzz lists establish silence. No split
here supplies a second encounter.

Use the [two T-505 inputs](../../experiments/README.md#t-505-norwegian-pressure-time)
in an external directory D. The [plan](../../experiments/depth-age/plan.md)
lists fields, versions and selection rules. Credit Tiago A. Marques
and the field and annotation teams for [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
Wensveen et al. and the 3S team for [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
and Kvadsheim, Lam and the cruise team for the [S164F](../../SOURCES.md#s164f-double-deployments)
timing convention via [T-505](../current/pressure-time.md). No separate
data license identified. Keep both originals local.

Run from the repository root with Python 3.12 in a fresh environment.

```sh
python -m pip install numpy==2.2.6 pandas==2.3.3 xarray==2025.6.1 rdata==1.1.0
python -I experiments/depth-age/test_method.py &&
python -I experiments/depth-age/age.py "$D"
```

Expect seven tests, `Freshness decision fail` and 0 of 101 drifts.
The reader checks the [two digests](../../experiments/pressure-time.sha256).
Warnings about POSIX classes refer to reading numeric UTC seconds.
A separate tree search for rhythms and direct indexing of the
pressure grids reproduced all 20 link scores and all 61 age rows
to the printed precision, the omissions and the decision.
