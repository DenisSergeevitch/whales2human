# T-440 · Does one whale's click rate recover like another's?

**The planned rule made 155 of 185 forecasts worse, improved 23 and
left 7 unchanged.** A simpler rule helped on July 1, but that gain
depended on one pursuit. It lost on July 5. We retire the forecast.
These are two previously studied pairs of whales.

@alex-karo · [#440](https://github.com/DenisSergeevitch/whales2human/pull/440)
· [Plan and decisions](../../experiments/buzz-rebound-plan.md)
· [Replay](../../experiments/README.md#t-440-click-rate-recovery)

## What did we predict?

During a pursuit a whale makes a rapid series of clicks called a buzz.
When the rate falls and rises again, how large is the recovery?
At each low point, measure the drop from the highest earlier rate
and the rise to the highest later rate. Keep the smaller of the two.
Take the largest such value, or zero if there was no recovery. For
example, a drop of 10 clicks per second followed by a rise of 6 scores 6.

At the marked start of whale B's buzz, forecast this size in its first
eight complete half-second bins. We skip the initial partial bin.
In the test cases the first full bin began 0.01–0.41 s after the marked
start. The eight bins cover four seconds and **end 4.01–4.41 s after
the marked start**. The forecaster knows a buzz is starting. An analyst might
need later clicks to identify that start. No current B rate enters the
forecast. We predict an acoustic action during a marked pursuit. We
cannot tell if B will hunt or if B already changed course.

We used [Isojunno and Miller's Norwegian records](../../SOURCES.md#s101b-buzz-tables).
A peak count can include falls without rises
([#234](https://github.com/DenisSergeevitch/whales2human/pull/234)).
[An earlier test](https://github.com/DenisSergeevitch/whales2human/pull/190)
had no positive cases in its selected sample. Here a small rise counts.
We test the order of rates beyond their range. See also
[T02](../current/shared-rhythm.md), [tilt](buzz-peaks.md),
[mid-buzz movement](mid-buzz.md), [opening rate](https://github.com/DenisSergeevitch/whales2human/pull/280)
and [pauses](https://github.com/DenisSergeevitch/whales2human/pull/153).
These analyses share recordings.

## Forecast and comparison

P is B's preceding buzz, which must have ended within 600 s. A is the
latest buzz on another tag that ended 30–600 s before B started. Select
before checking data quality. Never go back to an older usable mark.

1. Repeat P's recovery, or use P's history. History includes recovery,
   duration, maximum rate, mean depth, vertical speed, body acceleration
   and time since the end.
2. Context adds those measurements from A and the absolute difference
   between the two mean depths. For A's recovery use the average over
   all 720 orders of the six middle bins. This preserves the endpoints
   and the set of rates. Both history and context predict the mean
   outcome of the 20 closest training cases. Scale distances by training
   standard deviations.
3. For the planned forecast add a quarter of A's actual recovery minus
   a quarter of its shuffled average to context. We expected a larger
   recovery on B after an unusually large one on A.

Use 18 July 2005 for development. Omit the case itself from its neighbors
for the development score. It shares scaling and pursuits with other
training cases. Keep each 2017 deployment together across midnight and
in both directions. Average squared error in Hz² within each recipient,
then give recipients equal weight. Lower is better.

| Group | Positive B / scored | Distinct A | Repeat | History | Context | Planned | Better / tied / worse vs context |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005 | 70/225 | 102 | 1.990 | 1.163 | 1.078 | 15.793 | 11 / 0 / 214 |
| July 1 | 25/71 | 34 | 76.087 | 45.581 | 45.757 | 79.724 | 1 / 2 / 68 |
| July 5 | 48/114 | 46 | 13.943 | 13.732 | 13.669 | 30.007 | 22 / 5 / 87 |

Both dates cleared the minimum of 20 cases and 10 A marks with varying
cue and outcome. Neither saved the required 2% over context or beat
history. Error rose for all four recipients. July 1 increases were
35.75 and 32.19 Hz² on 39 and 32 cases. July 5 increases were 28.51
and 4.17 on 30 and 84 cases.

## Why did it fail?

Reordering smooth sequences can create large dips. The update gave
impossible negative forecasts in 67 and 88 cases. Setting them to
zero still lost (48.243 and 15.532). At `sw17_182b_21`, even a
positive adjustment took 0.50 to 0.77 Hz for an observed zero.

We also gave each recipient its best constant correction in hindsight.
After subtracting each recipient's means from the cue and forecast
residual, the best nonnegative slope is the weighted sum of their
products divided by the weighted sum of squared cues, floored at zero.
On July 1 the best slope was .066. It saved only .406 of 43.123 Hz².
On July 5 the best slope was zero, even after dropping any one A.
Using A's raw recovery instead could save 2.019 on July 1, but again
zero on July 5. These bounds apply only to this family of linear
adjustments on these dates.

### A simpler rule and one influential pursuit

After scoring, move the context forecast a quarter of the way toward
A's actual recovery. This stays nonnegative. For comparison also move
it a quarter toward zero. Rotate the cue among distinct A buzzes in
end-time order within each tag. Keep all uses of each together. Count
all combinations of shifts, including the actual pairing.

| July | Toward zero | Toward A | Rotations as good, planned | Rotations as good, toward A |
| --- | ---: | ---: | ---: | ---: |
| 1 | 46.314 | 44.755 | 144/288 | 20/288 |
| 5 | 14.045 | 14.575 | 325/520 | 356/520 |

The direct rule saved 1.003 Hz² on July 1. One A buzz,
`sw17_182b_27`, supplied four forecasts. Its 6 Hz recovery moved
the forecast for `sw17_182a_27` from 0.8 to 2.1 Hz. The recorded
recovery was **44 Hz**. Remove just this target and the saving
becomes a **loss of .417**. Remove all four uses and the loss is .415.
On July 5 the direct rule lost .519–1.020 after any one A deletion.
At `sw17_186a_93` it lowered .60 to .45 for a 20 Hz recovery.

Both marks in the influential pair failed the authors' finer filter
and both contain a bin with zero detections. Missed detections could
produce a large apparent recovery. Requiring only P and A to pass
the finer filter left 37 and 17 cases. Direct error was 30.995 vs
30.421 and 96.311 vs 94.946 for context. Excluding any zero bin on
all three openings left 50 and 106 cases. Direct error was 1.756 vs
1.596 and 8.467 vs 7.677. That last check selects on the outcome.

## How stable is the result?

- Drop one A at a time. Planned error rose by 26.74–35.63 on July 1
  and 13.93–17.28 on July 5. Keep just the first use of each A and
  increases were 20.90 and 17.56. The rotation counts above exceed
  the 5% limit. Rotations can exchange different dive phases.
- Require P to end before A starts. Error still rose by 21.08 and
  20.19 on 18 cases per date. This reduces overlap with prior behavior.
  It cannot resolve changes between pursuits. No selected test window
  touched an experimental run. Moving A by ±10 s left increases of
  33.43–34.21 and 16.01–17.37.
- Rebuild the models with seven bins on the same cases to finish
  within four seconds of onset. Context, planned and direct errors
  were 45.629, 69.951 and 44.507 on July 1 and 9.600, 22.907 and
  10.127 on July 5. This is a sensitivity check on the same outcomes.

## Could the cue have arrived in time?

The original 185 forecasts stand. In a separate check suggested by
[@vezmenov](https://github.com/DenisSergeevitch/whales2human/pull/440#issuecomment-7899422409),
we compared two deadlines. The cue needs the end of A's eighth full
bin. Some context measurements need the end of A's whole buzz. In
each case we measured the time left until B's marked start.

All 185 pairs had [S299R](../../SOURCES.md#s299r-regular-search-trains)
positions for both wearers at their respective buzz starts. We matched
by tag and exact start to the millisecond. We divided the horizontal
great-circle distance on a sphere of radius 6,371 km by an assumed
1.50 km/s. We omitted cases with less time than this estimate, separately
for each deadline. We kept each forecast fixed and recomputed mean
squared error in Hz² with equal weight per recipient.

| Last information needed from A | July | Omitted | Kept | Context | Planned | Toward A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Eighth bin | 1 | 0 | 71 | 45.757 | 79.724 | 44.755 |
| Eighth bin | 5 | 2 | 112 | 14.572 | 31.851 | 15.498 |
| Whole buzz | 1 | 1 | 70 | 46.426 | 80.720 | 45.387 |
| Whole buzz | 5 | 6 | 108 | 14.499 | 31.835 | 15.433 |

The planned rule still increased error in every comparison. For
`sw17_186b_242` → `sw17_186a_178`, the eighth bin left 37.39 s
against an estimated 44.45 s. For `sw17_186b_247` → `sw17_186a_184`
it left 41.69 s against 45.24 s. Both still fell short at 1.55 km/s.
At 1.40 km/s one more July 5 case fell short for the eighth bin.
The whole-buzz counts stayed the same at both speeds.

These [modeled positions](https://github.com/DenisSergeevitch/whales2human/pull/401#issuecomment-7896272000)
can depend on later observations. They entered only this check after
scoring. We did not interpolate A's position to either endpoint or
measure the sound path. The estimates cannot establish arrival, a missed
cue or hearing. A separate calculation using elapsed times, unit vectors
and the saved original errors reproduced the exclusions and scores.

## Coverage, timing and correction

First exclusions in order. Missing bins include short buzzes. No ties.
We count marked buzzes, not independent clicks or responses.

| Group | Marks | Outside | P history | No A | Missing measures | P bins | A bins | B follow-up | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 | 586 | 107 | 38 | 138 | 0 | 54 | 7 | 17 | 225 |
| 182 | 230 | 64 | 43 | 45 | 0 | 4 | 1 | 2 | 71 |
| 186 | 466 | 63 | 29 | 192 | 8 | 48 | 5 | 7 | 114 |

Use the [2005](../../SOURCES.md#s95t-norway-deployment-clocks) and
[2017](../../SOURCES.md#s101t-paired-tag-times) deployment groups
and [recording offsets](../../SOURCES.md#s148m-norwegian-minute-records)
from [#119](buzz-peaks.md). The teams assigned buzzes to wearers by
audio review. No other tag had both boundaries within one second.
This cannot rule out echoes, competing clicks, missed detections
or wrong assignments. Millisecond rounding and a 30 s lead cannot
establish synchronization, distance or hearing. Prey and dive phase
can affect both whales. Two reused pairs give little information about
other encounters.

OpenAI Codex designed and ran the test. A separate calculation with
decimal times, all ordered triples of bins and an independent neighbor
search found that I had entered 40,047 instead of 39,947 seconds for
199a. This changed training cases. The earlier context and planned
errors were 1.152 and 15.548 in development, 46.006 and 79.736 on
July 1 and 13.766 and 30.035 on July 5. The [decision log](../../experiments/buzz-rebound-plan.md)
keeps the superseded scores. After correction the two implementations
agreed on all 410 sets of keys and primary forecasts within 1e-9,
both direct errors and all test rotation counts. This checks arithmetic
on the same recordings.

**Next test.** On new paired tags, verify which clicks reached B.
Independently mark the drop and rise on continuous audio, blind to
the other tag. Check every zero bin and track B's movement before
arrival. Test the direct rule once per A at similar prey depth.
