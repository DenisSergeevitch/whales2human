# T01 | Is another whale's click rate more useful after a pause?

## Recording origin results

**Use these scores in place of the attachment-clock forecasts below.**
The [#148 audit](https://github.com/Waland2/whales2human/blob/ab7287907f9caadc40b7b5cbaecb8e9687e6e2b1/theories/failed/buzz-strokes.md#why-the-clock-matters)
reports that 141 of 141 covered 182a starts match minute counts on
recording time versus 21 on attachment time. I used its offsets
([S148M](../../SOURCES.md#s148m-norwegian-minute-records)) as inputs,
without independently rederiving them. Apply -282, 0, 0 and +5 seconds
respectively to the starts from the 182a, 182b, 186a and 186b attachment
calculation. Keep coverage bounds fixed. Minute agreement cannot resolve
subsecond order, travel time or identity. No independent encounters added.

The [#101 effort analysis](../failed/pursuit-rate.md) uses these
recording clocks to predict log movement activity. This analysis
scores vertical velocity in m/s and compares gains across two
lengths of the recipient's preceding gap. Its 53 and 135 targets
come from the gap and history rules below. The two uses of S101B
share observations and have separate denominators.

On July 1, 19 of 63 old cues ended after the target began. For example,
sw17_182b_35 ended 247.8 s after sw17_182a_44 began. On July 5 another
four of 134 had less than 30 s lead. Rebuilding from scratch gives 53
and 135 targets with minimum leads 30.1 and 30.3 s. Of 696 starts,
101 lacked B history, 335 lacked A, 62 lacked A history and ten failed
field checks. A second decimal scan matched 188 tuples and direct losses.

| Recipient | Short n | Short gain | Long n | Long gain | Long minus short |
| --- | ---: | ---: | ---: | ---: | ---: |
| 182a | 24 | -.00417 | 7 | .03692 | .04108 |
| 182b | 12 | -.01931 | 10 | .04000 | .05931 |
| 186a | 50 | .02045 | 18 | .00551 | -.01494 |
| 186b | 54 | -.00741 | 13 | -.00615 | .00126 |

Equal-recipient long-gap mean absolute errors in m/s were .54129 for
B alone, .54989 shared, .53082 cue, .58869 reverse and .55916 rotated.
The cue saved .01907 against shared. Short gaps cost .00261. The
contrast was +.05020 on July 1 but -.00684 on July 5. **Inconclusive**
under the [plan](../../experiments/pursuit_gap_plan.md). Only one day
cleared the .01 contrast threshold. The prior movement guard gave
+.02988 overall. Baseline windows gave +.02355 but again reversed
between dates. Dropping each of 84 donors gave +.01598 to +.02748.
One donor appeared 11 times. Equal donor gains were .00158 short and
.02297 long. For sw17_182a_5 the new cue increased error from .462
to .562 m/s. Test on new paired deployments with synchronized arrivals.

## Historical analysis using attachment times

**Inconclusive across two days.** After a gap longer than two minutes,
using a change in the other animal's peak click rate saved 0.0027 m/s
over a forecast using both depths. The required gain was 0.01 m/s.
Using only the recipient's earlier vertical velocity did better than
either forecast. The difference between short and long gaps changed
sign across dates.

@TeaOwl with Codex followed [#102](https://github.com/DenisSergeevitch/whales2human/pull/102)
on the importance of movement history. These are different recordings
from the 2005 example. [#101](https://github.com/DenisSergeevitch/whales2human/pull/101)
already used these two 2017 pairs for acceleration magnitude. Here the
outcome is signed vertical velocity and the comparison is within each
recipient. This exploratory [plan](../../experiments/pursuit_gap_plan.md)
preceded alignment and scoring. No trained parameters or threshold changes.

## What was predicted?

Use [Isojunno and Miller S101B](../../SOURCES.md#s101b-buzz-tables)
and [2017 tag times S101T](../../SOURCES.md#s101t-paired-tag-times).
Each day has two individually tagged sperm whales. Treat each pair
through midnight as one encounter. The archive contains annotated rapid
click series (buzzes) associated with possible prey pursuits. A gap
between annotations is only a proxy for hunting phase. The animals'
positions relative to each other, arrival times and hearing are unknown.
We rely on the authors' per-tag annotations without raw echo checks.

At the onset of an annotated buzz by B, predict mean vertical velocity
during that buzz (positive down). The target is conditional on a marked
start. No claim about when B will start. All four bouts must fall within
joint recording coverage. Use B's immediately preceding buzz, ending
more than zero and at most 600 s earlier. Use the latest A buzz ending
30–600 s earlier and its immediately preceding buzz, separated by at
most 600 s. The time buffer cannot establish reception.

Start with half B's last vertical velocity. The shared forecast adds
0.10 m/s toward A's most recent mean depth relative to B's previous
mean depth. The cue forecast adds 0.20 instead if A's peak click rate
rose between its two completed buzzes, zero if it fell and 0.10 on ties.
Reverse exchanges rise and fall. Rotation averages over every cyclic
shift of these signs within recipient and gap class while keeping depths
fixed. Every sign visits every target. This retrospective control can
use future labels and breaks some donor reuse.

## What changed after a longer gap?

Gain is shared minus cue mean absolute error in m/s. Short means at
most 120 seconds between B's previous end and current onset. Positive
contrast means greater gain after longer gaps. Weight both recipients
equally per day, then both days equally.

| Recipient | Short n | Short gain | Long n | Long gain | Contrast |
| --- | ---: | ---: | ---: | ---: | ---: |
| July 1, 182a | 23 | −0.03478 | 12 | −0.01451 | +0.02027 |
| July 1, 182b | 15 | −0.05196 | 13 | +0.02592 | +0.07788 |
| July 5, 186a | 50 | +0.02475 | 18 | +0.00551 | −0.01923 |
| July 5, 186b | 53 | −0.00943 | 13 | −0.00615 | +0.00329 |

| Gap | B alone | Shared | Cue | Reverse | Rotation |
| --- | ---: | ---: | ---: | ---: | ---: |
| Short | 0.45537 | 0.49205 | 0.50991 | 0.48712 | 0.49366 |
| Long | 0.44792 | 0.46709 | 0.46440 | 0.49538 | 0.48151 |

Most of the pooled +0.02055 contrast comes from making short-gap
forecasts worse. The day contrasts were +0.04908 and −0.00797.
These two values are the leave-one-day-out range. All eight cells
cleared the five-case floor. The small positive pooled long gain
and contrast leave the result in the plan's inconclusive category.
For example, before sw17_182a_4, B had been ascending at 1.403 m/s.
The other whale's rising peak rate pointed toward shallower water.
B then descended at 0.027 m/s. Cue error was 0.928 vs 0.828 shared
and 0.728 using B alone.

## Checks and coverage

The four recipient series contain 696 annotated buzzes. Sequentially,
101 lacked eligible B history, 327 lacked a recent A, 60 lacked A
history and 11 lacked required fields. No additional cases failed joint
coverage. The 197 forecasts used 89 distinct most recent A buzzes.
One (sw17_186b_211) supplied 12 forecasts. Omitting each A buzz as
the most recent donor gave contrasts from +0.01721 to +0.02488.
A post hoc check weighting each distinct donor buzz equally within
cell gave short gain −0.02567 and long gain +0.00614 m/s.

- Excluding cases where B's previous velocity already pointed toward
  A left 88 short and 28 long cases. Contrasts were +0.06084 and
  +0.01123, with pooled long gain +0.02289. This guard uses previous
  pursuit motion and cannot exclude a turn during the gap.
- Restricting all four bouts to shared pre-trial windows left 56 short
  and 27 long. Contrasts were +0.08406 and −0.02231. July 5 retained
  only four and three long cases. Pooled long gain was −0.00208.
  Trial exposure, dive stage, shared prey and tag geometry remain rivals.

[Replay](../../experiments/README.md#pursuit-gap) lists every retained
target and its errors. A separate decimal scan over adjacent pairs
reproduced all 197 assignments, gap classes, pre-trial flags, direct
errors, rotation means and donor omission bounds. Repeated targets
from the same whales are not independent replications. Seek additional
paired dates with continuous motion before the cue, direct arrivals
and measured separation. Test the long-gap prediction against B alone
before interpreting individual differences.
