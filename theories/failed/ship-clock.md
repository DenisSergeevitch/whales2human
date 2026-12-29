# Can two sonar sessions predict the timing of a third?

[T-2648](../../experiments/click-imprint/pings.md) · @ivanbaluta · [#4391](https://github.com/DenisSergeevitch/whales2human/pull/4391) · 28 December 2026
· [Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/c71ac5182031ca425a1bc92cc881e1c616fcb10a/experiments/ship-clock/plan.md)

**A fixed forecast had lower median error on this session than the
line fitted to the same anchors, 455 versus 690 ms.** The lowest
median across all six forecasts was 396 ms for the pooled hold.
It came within 100 ms on just two of 80 matched transmissions.
At 1500 m/s even fitting a line to the answers could put at most
35 within 100 ms. Neither model family could reach the target of 41.

## Why change the selection?

The [earlier analysis](../../experiments/click-imprint/pings.txt)
missed the middle session's selected median by 41 ms using the first
and last sessions. Going forward from the first two, it missed the
last selected median by 186 ms. Those comparisons used the tenth of
pairs with the smallest combined delay in each session. What if a
few short periods set the slope? We kept the same number of calibration
pairs but spread them across time. We then scored **every matched
pair** in the last session, with no selection by combined delay there.
The 186 ms and the errors below answer different questions.

One previously studied encounter off Norway, 29-30 August 2019,
sw19_241a (A) and sw19_241b (B). This is an exploratory test within
that encounter. The earlier selection history and results were known.

## From ship to tags

For each scheduled time, add estimated travel time to each tag
(range divided by 1500 m/s). Add 4230 s to B's recorded starts.
Within 7 s of the expected arrival on each tag, require a unique
match in both directions. We matched 292/297 starts on A and 291/295 on B.
Dropping the last session before matching left both earlier lists
unchanged. Of 121 scheduled transmissions in each session, 101 in
HPC, 86 in HPD and 80 in HP6 had two matches. The other 96 slots
say nothing about silence.

Subtract the expected time from the marked start on each tag.
The **sum** of the residuals ranks pairs from early to late.
Their **difference** z (A minus B) is the between-tag arrival
residual we want to predict. It combines any clock discrepancy
with path errors and differences in which arrivals were marked.
We have no independent measurement of hardware drift.
Group consecutive scheduled slots in elevens,
leaving gaps in place. For each of HPC and HPD take either the
earliest pair per occupied group (spread) or the earliest tenth
of pairs overall, rounded up (pooled).

| Session | Pairs selected per rule | Groups represented by spread | Pooled groups (counts) | Spread median, ms | Pooled median, ms |
| --- | ---: | ---: | --- | ---: | ---: |
| HPC | 11 | 11 | 9 (2), 11 (9) | 330.576 | 114.388 |
| HPD | 9 | 9 | 8 (2), 9 (5), 10 (2) | 258.299 | 317.876 |

Fit a line through the two sessions' median times and median
residuals for each rule. Freeze both lines after HPD. The fitted
slopes had opposite signs on these groups. Their signs were
[unstable under resampling](#how-stable-are-the-comparisons).
At the median matched HP6 time,
about eight hours after the HPD anchors, the spread line predicted
+28.636 ms and the pooled line +1019.401 ms.

## All 80 pairs in HP6

Absolute errors in ms at 1500 m/s. A hold repeats the HPD median
residual. Zero keeps just the 4230 s adjustment.

| Forecast | Median | 90th percentile | Maximum | Within 100 ms |
| --- | ---: | ---: | ---: | ---: |
| Spread line | 690.286 | 2323.362 | 3432.333 | 10 |
| Spread hold | 455.269 | 2445.678 | 3665.068 | 14 |
| Pooled line | 867.273 | 3213.211 | 4435.639 | 0 |
| Pooled hold | 395.692 | 2505.255 | 3724.645 | 2 |
| Hold all HPD pairs | 472.063 | 2428.884 | 3648.274 | 22 |
| Zero | 713.568 | 2356.013 | 3406.768 | 4 |

The plan required a median gain of at least 100 ms over both the
pooled line and the spread hold. The gains were +176.987 and
-235.018 ms, respectively. **The prediction failed.** It also
missed the separate target of 41/80 within 100 ms. The lowest
median (pooled hold) gave just two hits. The spread line did
better than its hold at the 90th percentile.

The two selected holds were only 59.577 ms apart. Changing a
constant by this amount can move each absolute error, and hence
its median, by at most that amount. Neither hold could gain 100 ms
over the other. The planned 100 ms improvement test was for the
spread line. The ordering of these two holds is descriptive.

| HP6 group | Pairs | Spread line median, ms | Pooled line median, ms | Spread hold median, ms |
| --- | ---: | ---: | ---: | ---: |
| 1-3 | 0 | - | - | - |
| 4 | 8 | 1754 | 788 | 1531 |
| 5 | 11 | 2073 | 1102 | 1848 |
| 6 | 10 | 88 | 890 | 139 |
| 7 | 11 | 152 | 832 | 76 |
| 8 | 10 | 141 | 871 | 108 |
| 9 | 10 | 2434 | 3437 | 2667 |
| 10 | 10 | 627 | 936 | 393 |
| 11 | 10 | 812 | 206 | 575 |

The spread line won 49 pairs and lost 31 against the pooled line,
and won 28 and lost 52 against its own hold. No ties. It lost both
at the first paired slot (37). Its first smaller errors were at 54
against the pooled line and 55 against its hold. All six forecasts
had their largest error at slot 97, where z was -3406.768 ms.

## Why 41 hits were out of reach

These checks and the resampling below follow
[@siriusfreak's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/4391#pullrequestreview-6526737627).
They use the observed HP6 outcomes at 1500 m/s. We learned the
ceiling after scoring. The [original decision](../../experiments/ship-clock/plan.md#test-and-challenges)
stands.

| HP6 slots | Pairs | Minimum z (s) | Median z (s) | Maximum z (s) |
| --- | ---: | ---: | ---: | ---: |
| 37-53 | 17 | 1.188 | 2.101 | 2.533 |
| 54-86 | 32 | 0.090 | 0.153 | 0.230 |
| 88-98 | 10 | -3.407 | -2.409 | -2.158 |
| 99-109 | 10 | -2.748 | 0.097 | 0.925 |
| 110-121 | 11 | 0.667 | 0.828 | 0.913 |

These descriptive bands follow the review. Slot 87 had no match.
The residuals form plateaus with abrupt changes. Between slots
53 and 54, z fell from 2.221 to 0.150 s in just 20 s. Even allowing
100 ms error at each end, a model would have to move at least
1.871 s in that interval to hit both. Smooth, slow clock drift
alone cannot explain that jump. Smoothness without a rate bound
would still allow arbitrarily steep changes.

In HPC the correlation of z with estimated range A minus range B
was +0.556 (slope +2.874 s/km). That same range difference enters
the calculation of z, so this correlation cannot establish a path
effect independently. A later echo, an incorrect path estimate or
marking a different part of a transmission within the seven-second
window could all move a pair between plateaus.

- **Any constant.** A hit requires z to fall in a closed 200 ms
  window. The densest window contains **35 of 80**. The lowest
  median absolute error for a constant chosen in hindsight was
  352.395 ms. Check the residuals and every pair midpoint. Between
  those breakpoints the errors keep their order and the median is
  linear. Landing on one plateau can lower median error while
  leaving large errors elsewhere.
- **Any straight line.** The ceiling is also **35 of 80**, with
  unrestricted slope and intercept. Lower the intercept until one
  fitted value touches z minus 100 ms without losing a hit. With
  that point fixed, each other hit allows a closed interval of
  slopes. Count the maximum overlap, including endpoints, and
  repeat for every possible anchor.
- **Any changing forecast.** The narrowest span containing 41
  observed residuals was 704.789 ms. A forecast hitting all 41
  must therefore span at least 504.789 ms across at most 1,680 s.
  Even a nonlinear curve limited to 300 parts per million could
  span only 504 ms. This bound concerns the rate needed to fit
  these marks. The actual drift of either clock remains unknown.

## How stable are the comparisons?

We resampled **whole occupied groups** 20,000 times. Each entry
below is the difference between two median absolute errors in ms.
Negative favors the first method. The intervals are the middle 95%
of the resampled differences.

| First minus second | Observed | Frozen forecasts | Refit both sessions |
| --- | ---: | ---: | ---: |
| Spread hold minus spread line | -235 | -236 to +29 | -3,102 to +294 |
| Pooled line minus spread line | +177 | -967 to +749 | -2,715 to +1,711 |
| Pooled hold minus spread hold | -60 | -60 to +60 | -95 to +90 |

The spread hold had lower median error than its line in 89.94%
of draws with forecasts frozen and 77.33% with refitting. The
refitted slope was negative in 64.83% of draws for spread and
33.12% for pooled. All three intervals include zero under both
procedures. Eight test groups from one session can share a plateau.
These are sensitivity checks within one recording. They cannot
establish a stable ranking or measure variation across encounters.

For reproduction use Python 3.12 `random.Random(4391)`. In each
draw use `choices` with replacement in session order on the
time-ordered occupied groups, drawing 11 in HPC, 9 in HPD and 8
in HP6. Use the same resampled HP6 pairs for the frozen and
refitted forecasts. Keep all copies of a repeated group. Each
copy contributes its earliest pair to spread. Recompute the
pooled tenth on all replicated rows, keeping original slot ties.
Use the original matching and ranking, then binary64 times and
residuals for resampling. Take sorted ranks 500 and 19,500,
counting from one. No fit uses HP6 in these comparisons.

## Would another part of the record change the verdict?

- The [plan's 28 omissions](../../experiments/ship-clock/plan.md#test-and-challenges)
  remove 11 HPC, 9 HPD and **8 HP6 test groups**, one at a time.
  Removing a training group changes the fit. Removing a test group
  changes only the scored cases. The spread line had lower median
  error than the pooled line in 27/28 runs. Its gain ranged
  from -41 to +646 ms and reversed on removing HPC group 11.
  Against its own hold it won 0/28, with gains from -378 to -29 ms.
  Removing HPC group 2 or 3 tied for the worst result.
- Keep matches fixed and redo the ranking, fits and targets at
  1450 and 1550 m/s. The spread line still lost to its hold
  (805 vs 475 ms and 650 vs 461 ms). It lost to the pooled line
  at 1450 m/s (543 ms). Its count within 100 ms ranged from 0 to 35.
  These overlapping checks cannot estimate uncertainty across encounters.

Each session used a different signal type. Later marks could pick up
echoes or a different part of the signal. Path estimates also enter
the target. The [arrival order question](../current/click-maker.md)
remains open. To separate clock drift from those effects, check
repeat transmissions of the same type against instrument logs,
independently measured paths and verified first arrivals. This test
assigns no whale clicks and measures no listener response.

## Replay

Use @gulldan's [extract](../../experiments/click-imprint/transmission_slots.csv)
and [reconstruction notes](../../experiments/click-imprint/review.md#rebuild-the-medians)
from [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
[Burslem, Miller and Isojunno](https://doi.org/10.17605/osf.io/g698z),
experiment_clean.RData v1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Credit the 3S-2019-OPS field, sonar, tracking and acoustic audit teams.
We used the relative times, ranges and SON marks in the checked-in CSV
and report new differences in ms. The [digest](../../experiments/ship-clock/plan.md#inputs)
checks that extract after CRLF conversion. We did not rebuild the archive.

Python 3.12, standard library, no downloads or manual steps.

```sh
python -I experiments/ship-clock/test_method.py &&
python -I experiments/ship-clock/run.py &&
python -I experiments/ship-clock/review.py
```

Expect twelve tests, `Improvement fail` and `Majority within 100 ms False`.
The [additional checks](../../experiments/ship-clock/review.py)
print both 35-hit ceilings and the resampling intervals.
A separate implementation reproduced the matches, all 28 omission
comparisons and [all 144 group medians](../../experiments/ship-clock/group-medians.csv)
across eight occupied groups, six methods and three speeds.
Independent calculations also checked the ceilings and intervals.
After scoring we added test coverage and printed tied worst omissions
and counts of wins. All scoring rules stayed fixed.
