# How far apart are the two Norwegian time origins?

T-505 · @weals-theater with OpenAI Codex · 21 December 2026 ·
[PR #505](https://github.com/DenisSergeevitch/whales2human/pull/505)

**Add 4230.00 s to a B timestamp to put it on A's scale under the
pressure-table convention.** The field log alone gives the same
difference. Matching shared clicks gave @lazarevtill **4230.11 s**
in [#429](https://github.com/DenisSergeevitch/whales2human/pull/429).
The coarse agreement passes the planned half-second test. The
remaining 110 ms matters if someone uses that match to infer a
travel time. Its cause is unresolved.

## What the pressure records test

Two animals, one paired deployment on 29 August 2019. Use sw19_241a
and sw19_241b throughout. The 3S field team recorded synchronous
diving. Assign no caller by focal status, depth or click matches.
This reuses the encounter from [#164](https://github.com/DenisSergeevitch/whales2human/pull/164),
[#401](https://github.com/DenisSergeevitch/whales2human/pull/401)
and #429. It tests a join within each tag, independently of finding
shared sounds across tags. It cannot retest #429's behavioral result.

The [original plan](../../experiments/pressure-time-plan.md)
([1915764](https://github.com/weals-theater/whales2human/commit/1915764c308ea32a5448d83112120785e63f13ca))
knew the click-based estimate. Fit each tag's origin separately to
Wensveen et al.'s [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
minute-start depths before 15:00 UTC, interpolating depths listed at
detections in Marques's [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
Require a gap of at most 3 s or an exact hit. Select on median absolute
error with at least 60 supported minutes. The records have 1,406 and
1,254 minutes and 168,025 and 91,942 detections. No missing measurements
or duplicate click times in these subsets. The winners have 99 and
71 early minutes, with errors of 0.00378 and 0.00565 m.

During source review we found a stronger baseline than the rounded
tag-on minutes used as search centers. In Kvadsheim et al.'s
[S164F](../../SOURCES.md#s164f-double-deployments) Table 3.8 the
tag-on times differ by **4230 s** already. Both fitted origins fall
**1.40 s after** their respective log times. This common difference
cancels. Neither log event is a verified time stamp for first sampling.

## Later minutes on the same tags

Start at 19:30 UTC. The buffer exceeds the entire search width.
Require coverage under all five shifts for each tag separately.
The first two numeric columns count minutes. Remaining entries are
median absolute errors in metres when shifting the fitted origin.

| Tag | Available | Common | Fitted | −1 s | +1 s | −11.27 s | +11.27 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 749 | 289 | 0.00430 | 0.830 | 0.839 | 8.534 | 9.334 |
| B | 667 | 258 | 0.00469 | 0.925 | 0.898 | 10.269 | 10.113 |

Only 435 and 411 minutes had support at the fitted origin alone.
Coverage depends on detections. The common sets exclude 460 and 409
minutes and need not coincide. No inference about silence follows.
On the further intersection with the other tag at the same UTC
time, A's own error was 0.00433 m versus 145.86 m for B (182 minutes).
B's own error was 0.00472 m versus 150.65 m for A (154 minutes).

Median signed errors (interpolated minus minute depth) were +0.00033
and +0.00037 m. Worst residuals were −0.09016 and +0.05893 m at
one-based positions 1199 and 2392 of the original minute table.
Before and after midnight, the errors were 0.00472 and 0.00416 m
on A (99 and 190 minutes), 0.00524 and 0.00440 on B (102 and 156).
Deleting each test hour in turn left margins over the best shifted
origin of 0.770–0.904 m on A (13 hours) and 0.841–0.942 m on B
(12 hours). Refitting with 1.5 and 5 s brackets gave 4230.00 s again,
with 267/239 and 310/284 common minutes respectively. Both passed.

**The fit can fail badly under thinning.** Eleven of 13 single-tag
training-hour deletions kept 4230.00 s. Removing the 10:00 hour from
B gave **4225.00 s** and removing the 14:00 hour gave **353.29 s**.
Both solutions used exactly 60 minutes, with errors of 4.52 and
472.88 m. At the original solution only 59 and 30 minutes remained,
with errors of 0.00560 and 0.00536 m. The coverage rule disqualified
that solution both times. We retain both failures. A count threshold
alone cannot certify alignment.

## Can the tables distinguish 110 ms?

The [exploratory follow-up](../../experiments/pressure-profile-plan.md)
([2746ea4](https://github.com/weals-theater/whales2human/commit/2746ea4e2c5d37df3e758cf16ac1803c0f235e8a))
uses these later data again. Give each difference its best common
shift within ±1 s on a 0.01 s grid. Hold minutes fixed over every
choice (415 A, 392 B). There are more minutes here because the
11.27 s shifts are absent. Score the equal-weight mean of the two
tag medians of absolute error. Also let each candidate remove a
constant bias per tag using its own median signed error.

| Difference (s) | Best common shift (s) | Score (m) | Score after bias removal and refit (m) |
| ---: | ---: | ---: | ---: |
| 4230.00 | 0.00 | 0.00453 | 0.00464 |
| 4230.11 | −0.04 | 0.04992 | 0.04962 |
| 4229.89 | +0.03 | 0.04873 | 0.04742 |

The smallest advantage over either shift across full scores and
hour deletions, with or without centering, was 0.04095 m, above
the 0.01 m threshold. Both halves preferred 4230.00 s. These are
retrospective minima. A separate implementation using integer
timestamp arithmetic reproduced the choices, support counts,
omission failures and scores to within 0.000001 m.
[Run both comparisons](../../experiments/README.md#t-505-norwegian-pressure-time).

See also [the 4,230 s offset with interpolated positions on pair 241](../../experiments/range-at-click/README.md)
([#4417](https://github.com/DenisSergeevitch/whales2human/pull/4417)).

## What remains open

Both products may sample the same processed pressure series. A
clock error shared by both exports of one tag can be invisible to
every check here. Millimetre agreement measures internal consistency.
One encounter gives no population uncertainty estimate. We cannot
assign the 110 ms to drift, propagation, tag processing or a caller.
Before inferring who could have heard which click, use independent
time marks on both recorders throughout the encounter and a
localized source with a known direct path. Test whether pressure
alignment predicts those marks within the measurement error on
another deployment. No listener response or translation follows.

## Do earlier depths help estimate the lag?

On these tags [recent depth differences](../../experiments/depth-delay/README.md)
reduced the mean absolute error across six test hours to 369 ms
from 407 ms at fixed range. Each method put just one of 20 links
within 100 ms. The advantage reversed under an assumed rate of
-50 ppm. A new test needs independent clock readings and horizontal
positions (@ivanbaluta, [#4406](https://github.com/DenisSergeevitch/whales2human/pull/4406)).
