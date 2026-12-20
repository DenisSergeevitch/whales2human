# T-216 · How long will a second whale keep clicking?

The amount of regular clicking on one tag gave a small improvement
over a model of both animals on **both** test deployments. But a
model using the second whale’s history alone had lower error on
each. Adding the first whale’s unexpected activity to that stronger
model saved only 0.63% and 0.035%. On the second pair even the sign
depended on a short stretch of data. Retire this adjustment. The
first deployment has too few low-activity outcomes to assess stops.

@vezmenov · [#216](https://github.com/DenisSergeevitch/whales2human/pull/216)
· [plan and decision log](../../experiments/regular-time-plan.md)
· [replay](../../experiments/README.md#regular-click-time).
Follow [T02](../current/shared-rhythm.md) and
[T-95](shared-foraging.md). [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
compared strokes after buzzes, [#153](https://github.com/DenisSergeevitch/whales2human/pull/153)
pauses after pursuits. We test the time spent producing regular
clicks, including minutes without a buzz.

## Two records on the same clock

Use [Isojunno and the 3S team’s minute data](../../SOURCES.md#s148m-norwegian-minute-records)
from Norway. Separate tagged animals are documented in
[Teloni et al.](../../SOURCES.md#s95t-norway-deployment-clocks) and the
[3S 2017 report](../../SOURCES.md#s101t-paired-tag-times). Fit on
18 July 2005, sw05_199a/b/c. Transfer unchanged to sw17_182a/b on
1 July 2017 and sw17_186a/b on 5 July 2017. Overnight recordings stay
together. All three groups have been studied. These are exploratory
tests of a new feature with held-out groups for fitting.

Align Start_UTC directly. The common two-hour discrepancy with the
2005 attachment labels cancels within that trio. [#157](https://github.com/DenisSergeevitch/whales2human/pull/157)
checked elapsed depths. [#101](https://github.com/DenisSergeevitch/whales2human/pull/101)
checked buzz bins and found different offsets in 2017. No alignment
to behavior or application of an attachment correction here.
Separate devices give evidence about recipients. The summaries
cannot verify individual pulses, direct paths, distance, hearing,
or whether the whales were in acoustic contact.

The field notes call RC_prop a proportion. The values run from
0 to 60 and together with BUZZ_prop fit within 60 on every complete
selected tag minute, allowing numerical roundoff. Use the archive
scale as time in a minute. Zero marked regular time is compatible
with feeding clicks. Unknown time is excluded.

## Predict before the outcome minute

At B’s first depth measurement forecast regular time in the coming
minute. A’s most recent eligible bin ends 30 to under 90 s earlier.
Both whales must have been at least 100 m deep at their respective
bin starts and had some regular activity in the preceding minute.
Only baseline, with five complete prior minutes on each device.
The table shows sequential exclusions, counting one B minute once
per possible donor. Missing or nonbaseline A windows are included
in the A coverage column.

| Group | Start | B session or missing | B history | B depth or activity | A coverage | A depth or activity | Kept | Unique B | B below 30 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 | 6220 | 968 | 30 | 2882 | 448 | 1131 | 761 | 642 | 38 |
| 182 | 1951 | 1233 | 10 | 428 | 2 | 137 | 141 | 141 | 3 |
| 186 | 1834 | 754 | 10 | 378 | 372 | 139 | 181 | 181 | 19 |

Fit three ridge regressions in the trio. One predicts B from its
depth, recent movement and activity. A second adds A’s history,
completed movement, buzz time and count, and the difference in
depth. The third predicts A’s regular time from its own history,
movement and buzzes. This accounts for time occupied by feeding
and possible shared changes in dive behavior. Update the second
model by one tenth of A’s observed minus predicted regular time.
Bound each forecast to the range 0–60. No target-minute motion
beyond B’s first depth enters the forecast.

## Results

Mean squared errors, smaller is better. Weight each direction equally
within group. Rotation shifts A’s residual within direction, 999
draws. It keeps B’s actual history but can break slow joint changes.
The constant control uses the mean update in each test direction,
which requires hindsight.

| Group | Last B | B only | Both | Both + cue | Reverse | Constant | Rotation | Tail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 fit | 191.549 | 116.206 | 114.094 | 114.927 | 114.911 | 114.112 | 114.916 | .493 |
| 182 | 188.339 | 117.274 | 119.979 | 119.432 | 121.595 | 120.529 | 121.038 | .065 |
| 186 | 215.944 | 165.387 | 166.754 | 165.983 | 169.939 | 166.451 | 167.631 | .204 |

| A → B | Cases | A lead, s | Both | Both + cue | Wins / ties / losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| 182a → b | 71 | 41.2 | 75.954 | 74.852 | 39 / 1 / 31 |
| 182b → a | 70 | 78.8 | 164.004 | 164.011 | 35 / 1 / 34 |
| 186a → b | 90 | 67 | 109.430 | 109.780 | 42 / 0 / 48 |
| 186b → a | 91 | 53 | 224.077 | 222.185 | 44 / 0 / 47 |

The cue saved 0.46% against context on each date, missing the
required 1% and both direction checks. Each direction exceeded
40 cases. Only 186 had the required ten distinct low minutes.
Dropping one ten-minute clock block at a time gives savings in
squared units of .036 to .859 on 182 and −1.604 to 2.155 on 186.
Calibrating the context model on five previous eligible errors
gives +.851 and −.227. Adjacent forecasts share history. Two
deployments cannot support a population interval.

After A minutes without a buzz the cue helped in three directions,
but 186a → b lost .872 on 75. With a buzz only that direction
improved. Requiring at least 30 prior units on both tags leaves
both winning directions positive and both losing directions negative.
These splits offer no consistent correction.

In 186a → b, archive row names 23954 and 24713 give 18.8 units
on A against 48.74 predicted. The update moves B’s prediction
from 35.59 to 32.59 toward an observed zero. In rows 24083 and
24842, A had zero against 46.67 predicted. B reached 54.8 and
the forecast fell from 41.65 to 36.98, making the error worse.

## Could the same cue help B’s stronger forecast?

This check was [added after scoring](../../experiments/regular-time-plan.md#after-the-two-transfer-scores).
Apply the unchanged update to B alone. Error fell 117.274 → 116.540
and 165.387 → 165.330. Rotation tails .068 and .365. The constant
control reached 164.801 on 186. Dropping a ten-minute block on
186 gave cue savings of −2.133 to +1.364. Calibration gave +.959 and −1.492.

Even choosing a positive weight separately with hindsight, **without
clipping the final sum**, the best weights .113 and .052 would save
only .631% and .216%. For residual r and B-only error e (observed
minus predicted), the minimizing nonnegative weight is the positive
part of mean(er) divided by mean(r²), averaging directions equally.
This bound applies only to that linear addition. New synchronized
tags should document distance and enough transitions out of regular
clicking to separate common dive conditions from coordination.
