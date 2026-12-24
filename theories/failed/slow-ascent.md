# T01 · A male's slow click did not improve another whale's depth forecast

After a slow click we moved the predicted depth of another whale
30 m toward the surface. The five-minute error **increased from
189.17 to 191.95 m**. The first marked pixel could be too early.
Waiting an extra symbol width gave 108.74 → 116.36 m on a different
set of decisions. Retire this adjustment. These are exploratory
results for three tagged males on one day, 18 July 2005.

[Plan and changes](../../experiments/slow-ascent-plan.md) ·
[Replay](../../experiments/README.md#male-slow-clicks) ·
[Dive intentions](../current/dive-intention.md)

## Why try it?

[Oliveira et al., S378O](../../SOURCES.md#s378o-male-slow-clicks)
reported slow clicks often near the surface or on ascent. Could
one male's call predict another following him up? The strongest
alternative is a shared dive phase already visible in both tracks.
Here we use the same recordings as [#95](shared-foraging.md), but
different acoustic annotations and a movement outcome.

The authors assigned slow clicks by comparing arrival angles at
the two tag hydrophones with those of the wearer's usual clicks.
They set aside ambiguous assignments. A source directly ahead or
behind could still confuse this comparison. The team reports
2.5–4.9 km separations at tagging. Those are neither subsequent
ranges nor evidence of reception. Our outcomes come from pressure
on separate tags, independently of click timing.

## Can the figures share a clock?

In Figure 2b–d count the first red column after a gap over five
minutes. Use the zero and end ticks for elapsed time. Compare
[Isojunno et al., S23](../../SOURCES.md#s23-norway-sonar-states)
minute depths to the nearest vertical trace within one column,
excluding the frame and legend. Require room for both shifts.

| Tag | Table II clicks / bouts | Red groups | Minutes | Median distance at −30, 0, +30 min (m) | Mean at 0 (m) |
| --- | ---: | ---: | ---: | --- | ---: |
| 199a | 33 / 5 | 5 | 1039 | 24.23, .88, 21.77 | .91 |
| 199b | 36 / 6 | 6 | 759 | 73.56, .79, 64.62 | 36.34 |
| 199c | 61 / 3 | 2 | 759 | 171.44, .65, 193.16 | .80 |

The legend mask cuts through a deep dive on 199b. The trace
check tests alignment only. The red groups are well above that
corner. Do not recover a third bout on 199c by guessing a split.
No estimates of individual intervals or silence.

Use only start differences from [Teloni et al., S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
Table 1, which agree with the rounded local times in S378O.
See [#157](https://github.com/DenisSergeevitch/whales2human/pull/157)
on the two-hour label difference. Exclude A histories touching
the 199c audio gap as elapsed 2:00:46–2:29:36. The caption leaves
the clock unclear. Also excluding both possible time-of-day
readings changed no matched result at 0, 6 or 7 pixels.

## Forecast and comparison

At B's first minute ≥120 s after A's mark require B ≥30 m,
five minutes of earlier depths on both tags and B depth five
minutes later. Train on 4,335 complete baseline minutes on
the nine other S23 tags. Find the 30 nearest histories by scaled
distance on depth and its 1, 2 and 5 min changes. Add their mean
five-minute change to B's depth. Compare to moving that prediction
30 m shallower, flooring both at zero. This uses only prior
motion at issue. A large descent can exceed anything predicted
by analogous histories.

As a check on general bias, apply the same change to five other
times matched on **both** animals' histories and exposure states,
over ten minutes away from triggers. Their outcomes do not train
either forecast. They can come later in the record. Average
absolute error over B recipients within each A group, then equally
over groups. A lead required 5 m saved both absolutely and over
the matched saving, plus stability to dropping callers.

| Extra wait | Groups / decisions | Motion | With cue | Saving | Saving on controls |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 9 / 12 | 189.17 | 191.95 | −2.77 | −3.59 |
| Six pixels | 11 / 13 | 133.31 | 129.88 | +3.43 | −5.74 |
| Seven pixels | 11 / 13 | 108.74 | 116.36 | −7.62 | −6.08 |
| None, exclude ongoing rises | 7 / 8 | 202.12 | 215.86 | −13.73 | −8.83 |
| Seven pixels, exclude ongoing rises | 8 / 10 | 142.84 | 156.14 | −13.30 | −11.13 |

A pixel represents 77.6 s on 199a and 54.3 s on b and c.
A symbol extends left of the real time. Treat the first column
as an optimistic diagnostic. Wait seven pixels for a conservative
check. Neither establishes the actual arrival time. Of 26 possible
recipients, 11 were shallow and three outside B's record at
the first timing. At seven pixels nine were shallow, three outside
and one had only two controls during sonar exposure. Including
that case gave 118.75 → 127.62 m. All matched cases at both
endpoints were labeled post SON 05. Shared disturbance may persist.
The initial 60 control uses correspond to 49 distinct pair-times,
the delayed 65 to 63. Keep all these observations on one date.

## What breaks the forecast?

- At column 1696 on 199a, 199b was already descending at its
  minute 597. The forecast moved from 491 to 461 m. The animal
  reached 842 m. In contrast at column 1783 on a, b had risen
  101 m in the previous minute, and the adjustment toward the
  surface helped. All four initial cases already rising by ≥20 m
  improved, compared with two of eight others.
- Omit one marked group and initial savings range from −6.87 to
  +.63 m. With the seven-pixel margin every omission still loses
  (−11.38 to −5.38 m). Removing each caller in turn gives
  +.84, .00 and −6.87 m initially, then −7.08, −13.01 and −5.11 m.
  The nine identical mark-recipient pairs across the two timings
  give −1.53 and +1.64 m. These are sensitivity checks, not
  independent trials.
- Moving the original trigger by −60, +60 or +300 s gave
  −6.56, −9.21 and −1.82 m. Of the eight offsets from 0 to 7 pixels,
  only the **six-pixel delay** gave a positive saving. Predicting no movement scored
  308.53 m initially and 178.74 m with seven pixels. Moving that
  forecast up saved .91 and −2.73 m.
- After scoring, we checked every common reduction. Absolute error
  is linear between the reductions where a prediction reaches the
  observation or zero. The best savings over those endpoints,
  including no change, were **.90, 3.56 and .93 m** at 0, 6 and
  7 pixels respectively. Even the favorable alignment missed 5 m.

A second image reader found the same 13 groups. A separate join
from B's clock reproduced the forecasts, matched counts and
errors. On new dates seek exact slow-click times, measured arrivals
and recipients that have yet to turn. This test cannot exclude
a response faster than the plotting resolution.
