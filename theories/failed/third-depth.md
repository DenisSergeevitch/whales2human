# Does a buzz on one whale predict the other two closing their depth gap?

**The gap shrank in 65 of 115 cases after a marked buzz start
and 52 of 117 without one.** Yet a forecast using recent motion
and feeding history got slightly worse when we told it about
the start. This was a test on one Norwegian trio. Changing which
whale's clock we used changed 12 answers out of 232.

[T-641](https://github.com/DenisSergeevitch/whales2human/pull/641)
· @weals-theater with OpenAI Codex · exploratory
· [Plan before scores](https://github.com/weals-theater/whales2human/blob/56f606ce9227d4d387aa7141afd57cfd59833395/experiments/third-depth-plan.md)
· [Replay](../../experiments/README.md#third-whale-and-depth-gap)

## One cue, two other whales

A feeding buzz might mark a productive prey layer. If B and C
both head toward it, the gap between their depths may shrink.
We predicted a higher chance of closing by **at least 10 m in
two minutes** after a buzz start on A. Neither depth comes from A.
A competing explanation is that the whales were already converging
or in similar phases of a dive.

This reuses the trios in [#578](https://github.com/DenisSergeevitch/whales2human/pull/578),
which studied the third whale's buzzing after a change of source.
[#199](https://github.com/DenisSergeevitch/whales2human/pull/199)
selected one companion, [#334](https://github.com/DenisSergeevitch/whales2human/pull/334)
chose between donors and [#617](https://github.com/DenisSergeevitch/whales2human/pull/617)
tested speed convergence within a pair.

Train on [Isojunno and the field teams' minute records](../../SOURCES.md#s148m-norwegian-minute-records)
for a [single encounter crossing midnight](../../SOURCES.md#s95t-norway-deployment-clocks)
in July 2005. Take turns using 199a, 199b and 199c as A.
Give each role equal weight over its 660, 664 and 659 cases.
Test once on [Wensveen and the 3S-2019-OPS teams' records](../../SOURCES.md#s160w-norway-2019-paired-tags)
from 12 September 2019. Follow the [field assignments](../../SOURCES.md#s164f-double-deployments)
and #578. Use 255d for the acoustic cue and baseline mask only
because its pressure record is suspect. Omit 255a, a second
device on the wearer of 255b, and 254a from another experiment.
Field metadata conflicts leave some uncertainty in assignment.

Use B's boundary and C's most recent boundary. On the test,
B is 255b and C is 255c, sampled 43.2 seconds earlier. A's
cue minute ended 60 seconds before C's sample. A zero allows
other clicks and ongoing buzzes. Compare the absolute difference
at those two boundaries with that two minutes later on each
clock. Require complete baseline windows. Of 1,059 test boundaries,
572 lacked B or C coverage, 230 more lacked A coverage and 25
more were masked or incomplete. The 3,877 training boundaries
lost 1,656 and 238 at the first two steps.

## A small loss under either clock

The base forecast knows recent gaps, mean depths, the projected
gap if both maintain their last vertical speeds, their recent buzz
counts summed across the two binary flags per minute, and two
earlier flags on A. The update adds A's latest flag. Fit both
on 2005 with a .01 penalty on squared standardized slopes and clip
probabilities to [0,1]. Brier loss is mean squared probability
error. Smaller is better.

| Test clock | Cases | Training frequency | Straight projection | Base | Update |
|---|---:|---:|---:|---:|---:|
| 255b | 232 | .256902 | .060345 | .057903 | .057965 |
| 255c | 232 | .255547 | .060345 | .071082 | .071386 |

The primary standardized slope was **−.004318**, opposite the
prediction. Loss rose by 0.106% instead of falling at least 1%.
Retire the update. The improvement after a start (.062840 to
.062516) was outweighed by the loss without one (.053051 to
.053491). Of 232 decisions, 74 improved, 84 tied and 74 worsened.
The largest harm was at A/B/C rows 43467/42000/43007, with no
start. The estimate rose from .607522 to .615831. The largest
help was at 43290/41823/42830 after a start. The estimate fell
from .562864 to .551901. Neither gap shrank by 10 m.

- Dropping each successive half hour in turn left gains between
  −.0001043 and −.0000220. For 116 decisions spaced two minutes
  apart, gain was −.0003296. Of 232 cyclic shifts of the latest
  flag, including zero, 83 matched or beat the observed gain.
- Swap the clocks in **both** encounters and refit. Now 255b
  is sampled 16.8 seconds earlier than 255c. A's cue ended 103.2
  seconds before the earlier sample. The slope flipped to +.005310.
  Closing occurred in 61/115 after a start and 54/117 otherwise.
  This time 60 improved, 91 tied and 81 worsened. All eight block
  deletions still lost. Spaced gain was −.0001064 and 227/232
  rotations matched or beat the observed gain.

Codex selected the comparison and checked it with a second
implementation using table joins and augmented least squares.
All 464 test assignments, flags and outcomes agreed across
implementations, both probabilities within 7 × 10⁻¹⁴. A post hoc
comparison matched the same 232 A rows across clocks and counted
12 changed outcomes. The grids reuse one encounter and consecutive
windows overlap. Rotations are timing checks, with no independent
minute assumption.

The field teams attributed and annotated the buzzes. The tables
cannot establish direct sound arrival, reception, horizontal
distance or shared prey. The baseline masks also select records
retrospectively. A sharper test needs more trios with synchronized
positions, prey measurements and evidence of reception at both
other whales.
