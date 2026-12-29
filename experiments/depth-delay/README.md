# Did recent depths help estimate the delay between two tags?

[T-1514](../../theories/current/two-tags-one-lag.md) · @ivanbaluta · [#4406](https://github.com/DenisSergeevitch/whales2human/pull/4406) · 28 December 2026
· [Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/3ec84bb57d910c2f23d974f445cbce42d77c2d9e/experiments/depth-delay/plan.md)
· [Code](run.py) · [Tests](test_method.py)

**Recent depths cut mean absolute error from 407 to 369 ms when
each test hour had equal weight. Only one of the 20 estimates came
within 100 ms with either method.** The gain depended on the assumed
clock. A tighter rhythm match also failed one of the checks.

## What we asked

The two tags were on different whales off Norway, 29-30 August 2019,
sw19_241a (A) and sw19_241b (B). On the same encounter,
[#4401](https://github.com/DenisSergeevitch/whales2human/pull/4401)
fitted all 42 later links in hindsight. Even allowing either emitter at
a fixed separation put at most 35 within 100 ms. Here we estimated
the **magnitude** of the arrival difference on later groups after
freezing the fit. Those hit rates answer different questions.

Can the changing vertical gap help even if the horizontal component
is held constant? Given the first B time of a linked group, the
target was the absolute difference from the first A time after adding
4230 s to B under [T-505](../../theories/current/pressure-time.md).
A link needs both completed rhythms. We predicted no sign, caller or
click occurrence. This is an exploratory comparison on one reused
date. We knew the earlier timing and coverage counts.

## From two depths to a travel time

Use the pressure reading at the start of each recorded minute.
The grids are 25 s apart. Stop ten seconds before the B start.
Take the earlier of the two latest available readings. Interpolate
the other tag to that time using only readings before the cutoff.
All cutoffs preceded both starts. Deleting later readings and
inserting a reading on the cutoff left the inputs unchanged.
Repeat the lookup ten minutes earlier for the control.

During calibration multiply the absolute lag by 1500 m/s to get
an apparent distance R. For the fixed rule keep one R. For each
pressure rule subtract the squared vertical gap from R squared
and take the square root to estimate a horizontal length H.
Take medians within hours, then across hours. Freeze each fit.
Predict R divided by 1500, or combine H with the new vertical gap
by Pythagoras and divide by 1500.

Three of 22 calibration pairs had a recent vertical gap larger than
R. We kept them with H set to zero as planned. None required this
with older readings. These conflicts warn that the assumed clock,
straight paths and measured depths need not agree. The fitted
lengths below are model parameters, not measured positions.

## Which groups counted?

We knew that the first three hours of overlap had no links.
Hour numbers start at the end of that original calibration period.
We used the first three occupied hours (2, 4 and 5 with 17, 2 and
3 pairs) to fit the lengths and kept the six later occupied hours
for testing. The [split](plan.md#temporal-split) uses those known
counts. The first minute after each cutoff was skipped.

Match disjoint groups of 13 clicks on A to sliding windows on B by
all 12 gaps within 5 ms each. Match calibration and test separately.
Require unique links both ways and no shared B marks.

| Period | Whole A | Eligible A | Whole B | Eligible B | Matched | Reversed A gaps | Usable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Calibration | 2,100 | 719 | 20,693 | 9,379 | 22 | 0 | 22 |
| Test | 9,938 | 2,872 | 68,343 | 37,325 | 20 | 0 | 20 |

Every match was unique and disjoint. Neither pressure lookup lost a
case. Removing test marks left all calibration links unchanged.
Unlinked groups give no evidence of silence.

## Errors on the 20 later links

Mean absolute error in ms. Each occupied hour contributes equally
to the primary score. The last two rows pool the individual errors.

| Hour | Pairs | Fixed distance | Recent depths | Older depths |
| --- | ---: | ---: | ---: | ---: |
| 7 | 1 | 222.658 | 120.071 | 219.902 |
| 8 | 3 | 434.825 | 351.025 | 437.006 |
| 12 | 3 | 377.444 | 355.260 | 396.565 |
| 13 | 8 | 267.454 | 212.406 | 271.427 |
| 14 | 4 | 373.938 | 354.042 | 372.579 |
| 18 | 1 | 765.367 | 822.690 | 751.991 |
| **Mean across hours** | **20** | **406.948** | **369.249** | **408.245** |
| Median across pairs | 20 | 313.183 | 254.513 | 317.349 |
| Worst pair | 20 | 840.242 | 889.927 | 751.991 |

Recent depths beat fixed distance on 16 pairs and lost on four.
Against older readings they won 17 and lost three. No ties.
The largest errors came at pair 19 in B order for fixed and
recent, pair 20 for old. Within 100 ms the counts were 1, 1 and 0.

The planned gain was at least 10 ms over both comparisons.
The observed gains were 37.699 and 38.996 ms. Dropping each
calibration hour and refitting or each test hour and rescoring
left positive gains in all nine runs (10.388 to 56.703 ms over
fixed and 11.163 to 60.935 ms over old). **The primary rule passed.**
These checks measure dependence on parts of one recording.

## How much came from the reading time?

The recent and older rules also learned different horizontal
lengths. After seeing the scores we [specified a breakdown](https://github.com/ivanbaluta/whales2human/blob/ba921e6ba1b20babf8286dd6f0e3059652fa11f8/experiments/depth-delay/breakdown.md)
before calculating the crossed entries. Keep each fitted H and
change only the test readings. Entries are hour-weighted errors in ms.

| Horizontal length fitted with | Recent readings | Older readings | Gain from recent readings |
| --- | ---: | ---: | ---: |
| Recent depths (556.879 m) | 369.249 | 387.429 | 18.180 |
| Older depths (683.362 m) | 388.676 | 408.245 | 19.569 |

The fixed range was 683.363 m. Roughly half of the 38.996 ms
contrast corresponds to changing the readings at a given H.
Changing H alone contributed 19.426 or 20.816 ms depending on the
column. This is accounting on the same cases, with no new decision.

## What can reverse the result?

- Subtracting 110 ms from the assumed B offset left only 2.788 ms
  gain over fixed and 3.845 ms over old. Adding 110 ms gave 50.883
  and 52.546 ms. At -50 ppm the recent rule lost to both in all
  three offset settings. Pressure lookups stayed on the original
  grid. These are clock assumptions, not estimates of drift.
- At 1450 and 1550 m/s gains over fixed were 40.314 and 35.348 ms.
- Requiring 2 ms gap agreement removed one calibration pair from
  hour 5. All 20 test links remained. The hour-weighted scores
  were 379.028, 345.015 and 369.701 ms for fixed, recent and old.
  Omitting hour 7, which had one link, made recent readings lose
  to old by 7.494 ms. **The stricter replay failed the omission rule.**

Changing horizontal distance, indirect paths or a third whale
could produce lags these models miss. Both tags were in a sonar
experiment. Excluding exposed tags leaves no encounter. The two
data products can share pressure processing. Before using this for
caller assignment, test a new pair with independent clocks, direct
arrivals and horizontal positions. No listener behavior is measured.

## Replay

Use [the two T-505 inputs](../README.md#t-505-norwegian-pressure-time)
in D outside the checkout. The script verifies [both hashes](../pressure-time.sha256).
[Sources and fields](plan.md#same-date-two-products) credit Tiago A.
Marques for [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
Wensveen et al. for [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
and Kvadsheim, Lam and 3S-2019-OPS for the [field record](../../SOURCES.md#s164f-double-deployments).
No separate data license identified. No raw records included.

Python 3.12 in a fresh environment, from the repository root.

```sh
python -m pip install numpy==2.2.6 pandas==2.3.3 xarray==2025.6.1 rdata==1.1.0
python -I experiments/depth-delay/test_method.py &&
python -I experiments/depth-delay/run.py "$D"
```

Expect nine tests, then `Decision pass` at 5 ms and `Decision fail`
at 2 ms. Warnings about POSIX time classes are expected. The
program checks numeric seconds, minute spacing and grid offset.
A separate implementation reproduced the links, pressure lookups,
scores, omissions, clock and speed checks and the later breakdown.
