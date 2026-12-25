# Do one whale’s feeding buzzes predict where another slows down?

T-375 · [#375](https://github.com/DenisSergeevitch/whales2human/pull/375) ·
@9yocat-rgb with OpenAI Codex · exploratory · **retire this forecast**

A [feeding buzz](../../SOURCES.md#s160w-norway-2019-paired-tags) is a rapid
burst of clicks associated with a prey capture attempt. Suppose whale B
is climbing toward a depth where whale A buzzed more often than expected.
Will B slow down there?

**The location of A’s buzzes did not improve the forecast.** Across
four [Norwegian tag pairs in 2019](../../SOURCES.md#s160w-norway-2019-paired-tags),
the root mean squared error for B’s next minute of vertical travel went
from **30.31 to 30.35 m** when the forecast used this cue. B’s own
history alone did better at **29.28 m**. The rule helped on two pairs
and hurt on two. The recordings cannot establish that B heard A.

[First plan](https://github.com/9yocat-rgb/whales2human/commit/3e0cbb971d075e62ad9d1b60c215613e45b83719)
· [Decisions and earlier scores](../../experiments/path-buzz-plan.md)
· [Frozen 2019 test](https://github.com/9yocat-rgb/whales2human/commit/1bf358d28026af6cc8ad109a2f8b66be8842a851)
· [Reproduce every forecast](../../experiments/README.md#feeding-buzzes-and-vertical-progress)

## Two climbs

In both cases B was speeding up. A had more marked minutes than expected
near B’s projected path. All distances below are metres of ascent.

| A → B | A cut / B cut | Previous two rises | Context → with cue | Actual next rise |
| --- | ---: | ---: | ---: | ---: |
| 259a → 259b | 16163 / 16464 | 29.41, 56.17 | 42.13 → 36.13 | **118.15** |
| 255c → 255b | 15335 / 14330 | 63.81, 101.15 | 85.80 → 81.59 | **30.62** |

In the first case, four of A’s ten rising minutes had a marked buzz
start. Only one minute fell near the projected path, row 16162. It
had a start and ended 84 seconds before B’s forecast. One mark against
0.4 expected lowered the prediction by 6 m. B more than doubled its
pace. In the second case both nearby minutes had marks, against
1.16 expected. The adjustment helped but still missed by 51 m.
The cue stays positive in both cases under the depth check below.
Cuts are one-based positions in the original
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
`mtab`, counted from the first data row regardless of R row names.

## What was predictable at the cut?

Take B at a minute boundary, at least 100 m deep after two consecutive
moves of at least 20 m each in the same vertical direction. Measure
progress one minute later in that direction. A reversal counts negative.
Project one more step at the latest speed. Extend this depth interval
50 m at both ends to allow for coarse timing. **Near** refers only to
depth. Horizontal separation and prey depth remain unknown.

Use five complete minutes of B and 20 of A. Cut A at the last recorded
minute boundary at least 60 seconds before B’s forecast (66.2–113.8 s
earlier in 2019).
Use depth at the cuts and earlier stroke counts and buzz starts.
One or more starts mark a minute. An explicit zero permits ongoing
buzzes and other clicks. Missing labels disqualify the history.

Represent each A minute by the average of its two boundary depths.
Separate rises of at least 20 m, descents of at least 20 m and smaller
changes. Within each class with n minutes, k marked and h near, expect
h × k / n marked minutes near. Sum across classes. This allows for the
time A spent there and its overall activity during each kind of movement.
Abstain unless some class visited both near and far, with both marked
and unmarked minutes in that class.

**Cue s** = (marked minutes near − expected) / all minutes near.
Subtract **10 × s metres** from the context prediction. A surplus
lowers the prediction, a deficit raises it and a tie leaves it unchanged.

Compare carrying on at the last speed, a model using B alone and one
adding context. B supplies depth, direction, recent progress, strokes
and buzz history. Context adds A’s depth and movement, relative depth,
strokes, time lag, n, k and h by class and expected marks near. Fit
both by ridge regression (penalty 20, free intercept, training-only
scaling) on all covered transits before abstaining. See
[`inputs`](../../experiments/path_buzz.py) for all 9 and 27 predictors.
Both whales could independently slow at the same prey layer. Even the
context model cannot exclude that explanation.

## How often did it help?

Score all models on the same supported minutes. Average squared errors
within each pair, pooling both directions, then give each pair equal
weight. Lower is better. A win is a smaller error
than context on that minute. A run is uninterrupted travel of at least
20 m per minute in the same direction. Group both tags and overnight
recordings by deployment. Dates below give the first day of overlap.

| Pair and start | Decisions / runs | Win / tie / loss | Continue | B alone | Context | With cue | Saved m² |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199a/b · 2005-07-18 | 78 / 35 | 41 / 0 / 37 | 453.57 | 455.11 | 559.84 | 553.40 | +6.44 |
| 182a/b · 2017-07-01 | 37 / 22 | 19 / 0 / 18 | 587.08 | 628.38 | 633.06 | 649.78 | −16.72 |
| 186a/b · 2017-07-05 | 63 / 13 | 27 / 0 / 36 | 561.28 | 577.43 | 751.27 | 772.20 | −20.94 |
| **Development** | **178 / 70** | **87 / 0 / 91** | **533.98** | **553.64** | **648.06** | **658.46** | **−10.41** |
| 241a/b · 2019-08-29 | 438 / 123 | 222 / 3 / 213 | 1479.04 | 1215.43 | 1269.20 | 1254.74 | +14.45 |
| 244a/245a · 2019-09-02 | 66 / 17 | 39 / 1 / 26 | 474.88 | 534.75 | 655.44 | 637.67 | +17.77 |
| 255b/c · 2019-09-12 | 317 / 41 | 153 / 1 / 163 | 1024.62 | 1023.54 | 975.75 | 993.03 | −17.28 |
| 259a/b · 2019-09-16 | 88 / 26 | 44 / 1 / 43 | 741.02 | 655.21 | 773.47 | 798.76 | −25.29 |
| **2019 test** | **909 / 207** | **458 / 6 / 445** | **929.89** | **857.23** | **918.46** | **921.05** | **−2.59** |

We left each early pair out in turn, then fit on all 603 early transits
to forecast 2019. In the raw 2019 counts B made less progress than
in its previous minute on 230/399 surplus minutes (58%), 298/504 deficit
minutes (59%) and 4/6 ties. The win counts ignore the size of the misses
and the weighting by pair.

**Uncertainty.** Within each 2019 pair both choices of recipient agree
on the direction of the gain. Dropping each pair in table order gives
−8.27, −9.37, +2.31 and +4.98 m² saved. Even the best deletion misses
the planned 1% improvement. Four groups provide little precision about
new encounters. The 909 overlapping windows use just 2,926 distinct
A minutes (995 marked) for 18,180 minute slots. The test exceeded the
[minimum support](../../experiments/path-buzz-plan.md#predictions-and-challenges)
of 30 decisions, 10 runs, two pairs with at least five cases and five
cases of each sign. We required improvement on at least three pairs.

## Could timing, depth or the size of the update explain the loss?

| 2019 check | Decisions | Context → with cue, m² |
| --- | ---: | ---: |
| B had yet to slow (last speed ≥ previous) | 474 | 846.76 → 860.22 |
| First supported decision per run | 207 | 1184.43 → 1180.47 |
| Use A’s minute-start depth, reselect and refit | 899 | 881.82 → 887.40 |
| Before the first baseline break on either tag | 560 | 828.26 → 833.97 |
| Cue sign forced by the depth bounds | 559 | 939.74 → 952.44 |
| Remaining cases | 350 | 896.84 → 888.69 |
| Require B’s endpoint inside baseline, refit (post hoc) | 906 | 923.73 → 926.23 |

- **Prior slowing.** The small improvement without prior slowing in
  development (619.56 → 613.03 on 74) reversed in 2019. First per run
  did improve in 2019, but B alone scored 1028.99 there. On all 909
  the same adjustment also hurt continuation (929.89 → 933.32)
  and B alone (857.23 → 863.44).
- **Placement.** Rotate the ordered marks within each motion class by
  a common fraction of its length rounded down. Averaging over the
  128 distinct intervals by width gives 928.00 m². Shifts matching or
  beating the cue cover 11.44% of the range, above the 5% limit. Overlapping windows
  can move the same mark differently. This is a placement check, with
  no population p-value. Marking the k deepest minutes per class gave
  927.49 overall, but beat the cue on 241 (1244.17 vs 1254.74).
- **Uncertain depth.** Let each minute take any depth between its
  endpoints, assuming no overshoot. Each near minute contributes its
  mark minus k/n to the numerator. Add all unavoidable contributions.
  Among partly overlapping minutes, add only negative ones for the
  minimum and only positive ones for the maximum. In 217 cases either
  sign is possible. In 133 more the numerator can reach zero, possibly
  losing support. The table scores the original predictions in these
  groups. Even a fixed sign leaves the magnitude uncertain.
- **Weight.** For any nonnegative multiplier a the saving is
  `2aC − a²V`. C is the pair-weighted mean of s times context error
  (forecast minus actual), V the weighted mean of s². In 2019
  C = 0.428979 and V = 0.111666. Even choosing a = 3.842 in hindsight
  saves only **1.648 m² (0.18%)**, below the required **9.185 m²**.
  The planned rule also failed directly by losing on average.
- **Limit of that bound.** After seeing the results, we let a curve
  use every answer. Subtract any nondecreasing function of s that is
  zero at zero. Weighted isotonic regression fits each side separately
  with equal corrections at tied values. The maximum saving is 10.466 m²
  from predicting more progress on deficits and 3.344 from less progress
  on surpluses. Together these clear 1% in hindsight (904.66 m²) but
  still trail B alone. This is an upper bound on this sample for that
  family of corrections. All these dates are now used.

## Which rows and whales count?

Read left to right. Each exclusion removes the row from later columns.
History failures include baseline, clock coverage or missing inputs.
Follow-up requires one finite B depth exactly 60 seconds later.

| Pair | B rows | B history | Shallow | Movement | A history | No follow-up | Abstain | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 | 2338 | 493 | 913 | 601 | 53 | 1 | 199 | 78 |
| 182 | 1951 | 1243 | 426 | 183 | 8 | 0 | 54 | 37 |
| 186 | 1834 | 764 | 256 | 416 | 163 | 0 | 172 | 63 |
| **Early** | **6123** | **2500** | **1595** | **1200** | **224** | **1** | **425** | **178** |
| 241 | 2660 | 628 | 751 | 538 | 72 | 1 | 232 | 438 |
| 244/245 | 2848 | 535 | 781 | 652 | 682 | 0 | 132 | 66 |
| 255 | 1551 | 249 | 429 | 216 | 88 | 0 | 252 | 317 |
| 259 | 1715 | 384 | 398 | 506 | 232 | 0 | 107 | 88 |
| **2019** | **8774** | **1796** | **2359** | **1912** | **1074** | **1** | **723** | **909** |

- [Isojunno and the 2005 and 3S teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records)
  supplied the early minute records. Use `Session == "Baseline"`
  and recording times. The common two-hour difference from the
  [Teloni et al. 2005 deployment clocks, S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
  cancels between tags. Select 199a/b for the reported sighting together,
  excluding c. The final 484 minutes on 199a and first two on 186b lack
  start counts. All 2017 training endpoints precede the first no-sonar
  passes in [Lam et al., S101T](../../SOURCES.md#s101t-paired-tag-times).
- [Wensveen et al. and 3S-2019-OPS, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
  supplied the four test pairs (experiments 1, 3, 8 and 9). Use field
  assignments, one pair per experiment. Exclude 255d for sensor failure
  and [248 and 250 for double tagging](two-tags.md), documented by
  [Kvadsheim, Lam and colleagues, S164F](../../SOURCES.md#s164f-double-deployments).
  The study’s `fitBool_baseline` includes post-exposure periods.
  Require baseline through the cuts. One training endpoint (B cut 23651)
  and three test endpoints (B cuts 489, 637 and 16346) fall outside
  B’s mask. The last sensitivity above removes them, fitting on 602.
- The teams assigned buzzes to wearers independently of this prediction.
  The 2019 annotators listened and inspected spectrograms. These tables
  cannot separate competing clicks and echoes afresh, measure travel
  time or confirm direct arrivals at B. A minute can contain several
  starts. We count marked minutes. We cannot rule out repeat animals
  across deployments.

This extends [T01](../current/dive-intention.md) to ongoing travel.
Earlier work on these recordings considered [shared foraging](shared-foraging.md),
[reversals](repeated-buzz.md),
[B’s next buzz](https://github.com/DenisSergeevitch/whales2human/pull/273),
[levelling off](https://github.com/DenisSergeevitch/whales2human/pull/300)
and [maximum dive depth](https://github.com/DenisSergeevitch/whales2human/pull/331).
This test asks whether **buzz placement at fixed activity** helps
predict **one minute of progress**. Codex designed and ran the test and
[reconstructed every case](../../experiments/path_buzz_check.py) from
the same files. No independent biological replication is claimed.

**Next test.** On new simultaneous recordings, identify both whales,
locate arrivals on B’s tag and measure their separation and prey depth.
Compare entries into similar layers at matched B speed and posture,
checking whether deceleration begins before A’s buzz can reach B.
