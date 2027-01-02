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

## Comparing depths at the same instant

**Simultaneous depths change 11 of 232 answers.** The original
clock swap caught all 11 and flagged one extra. A simple buzz warning
improves on motion only among cases already closing in depth.
Local permutation does better overall. The [continuous trace](#checking-the-other-124-cases)
fills the gaps in the first check below.

@TeaOwl with Codex · [#3352](https://github.com/DenisSergeevitch/whales2human/pull/3352)
· [Plan and later challenge](../../experiments/third-clock-plan.md)
· [Replay](../../experiments/README.md#third-whale-and-depth-gap)

This exploratory audit reuses the September trio above. We knew
@weals-theater's #641 outcome and its 12 changes when exchanging
clocks. We also used the same date in #3334, #3344, #3347 and #3351.
We leave the original fit and retirement intact. The original study
only counted disagreements. We asked if that count bounds the error.

### Hold the forecast instant still

Keep 255b's forecast time and depth. In the original comparison
255c's last depth was already 43.2 s old. Swapping clocks also moves
the prediction time. Instead measure 255c at the two 255b endpoints,
120 s apart. Use pressure values at listed clicks from
[Marques and the 3S teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
with the [255c origin from #2964](../../experiments/buzz-marks/recordings.csv)
and [#505's interpolation limit](../current/pressure-time.md).
An exact observation or a bracket at most three seconds wide qualifies.
These later samples only score outcomes. Pressure may come from the
same sensor as the minute record. This checks timing consistency.

There were 105,481 unique times and no ties. At 311 supported
baseline boundaries on 255c, median absolute error against the
minute depth was .011 m, maximum .296 m. The origin is a retrospective
alignment using this record. Moving it by −2 or +2 s gives median
errors 2.34 and 2.31 m. These tests cannot bound drift.

Of the same 232 cases, 42/115 with a marked start on 255d and
66/117 without have both endpoints. Missing first only, last only
and both respectively account for 22, 20 and 31 after starts, and
20, 22 and 9 after zeros. Detection coverage may select dive phases.
The 255d flag is a wearer annotation with uncertain assignment.
A zero allows ongoing clicks. The tables do not establish a direct
path to either whale, exclude echoes or date a response.

| A row | Flag | Original closure in m | Simultaneous closure in m |
| --- | ---: | ---: | ---: |
| 43266 | 0 | −14.3 | +97.4 |
| 43364 | 0 | +79.6 | −72.5 |
| 43382 | 0 | −23.9 | +16.7 |
| 43394 | 1 | +48.6 | −134.7 |
| 43442 | 0 | −13.0 | +39.9 |

Positive means the absolute depth difference shrank. Horizontal
distance is unknown. The threshold is +10 m. Nominally 5 to 129
answers can change allowing either outcome on missing rows. At
−2 and +2 s there are 4 changes in 123 and 3 in 95. Only 43382 and
43394 change at all three origins. Both fall in the same half hour.
Deleting that block removes both. Across the three origins the
conservative count spans 2 to 157.

### Can the cue beat recent movement?

The simpler forecast here assigns .75 when continuing the last
minute's signed relative velocity predicts closure, .25 otherwise.
Add .05 after a marked start on 255d. The cue minute ended 103.2 s
before the forecast. Freeze the forecast on the original lagged
depths, then score the same predictions with each label. Lower Brier
is better. The first control averages every nonzero rotation of the
cue on covered rows. After scoring we added expected loss over all
permutations within ten-minute UTC blocks, including identity.

| Sample | Closures | Motion | Add cue | Rotate | Local permutation |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original depths, all 232 | 117 | .092672 | .090571 | — | .090981 |
| Original depths, covered 108 | 51 | .085648 | .082454 | .086296 | .083043 |
| Simultaneous, same 108 | 52 | .108796 | .106528 | .109072 | .105687 |

On aligned endpoints 27/42 close after starts and 25/66 after zeros.
The update beats motion and global rotations on both labels. The
gain over motion ranges from .001223 to .003376 when deleting each
half hour from scoring. But where the lagged gap already shrank
at least 10 m, error falls from .082108 to .075637 on 51 rows.
Elsewhere it rises from .132675 to .134167 on 57 rows.

Only 70 covered rows have both flag values in their local block.
On these rows the aligned score is .114964 with the cue, .113667
with local permutation and .111429 increasing every forecast.
From the click list alone even the sign of full-sample gain is uncertain. Assigning
all missing labels zero or one gives −.014278 to +.017188. Overlapping
windows on a single encounter cannot establish a response beyond
shared prey or dive phase.

A separate scan reconstructed both grids, the forecasts from past
inputs alone, decimal-time brackets, every covered outcome at all
three origins, rotations and local control scores. No new encounter
was tested. Future tests need continuous synchronized depths
independent of click coverage and measured arrivals.

### Checking the other 124 cases

After the first check we located a continuous 255c pressure trace
in [Kvadsheim et al., S300F Appendix B](../../SOURCES.md#s300f-norwegian-depth-plots)
via [#300](buzz-ffi.md). We [recorded the checks](https://github.com/TeaOwl/whales2human/commit/7539f92576d14568faad4c6ff23e71c4ef12361d)
before scoring the plot. Page 313 has both black and magenta paths.
The first spacing inspection included both. We initially retained the black
trace alone, 10,145 vertices at 10,076 distinct times. Following
[@sergey-nechaev’s replay](https://github.com/DenisSergeevitch/whales2human/pull/3352#issuecomment-8100223821),
we now use both paths, 76,608 vertices at 75,917 distinct times.
All 696 paired labels and all scores are unchanged. Use the
[#2964 reader](../../experiments/buzz-marks/plots.py) with its
fixed .43 s depth lag and brackets up to 6.1 s.

The median absolute difference at 415 baseline boundaries fell from
.071 m with black alone to .028 m with both paths.
Across both endpoints of the 108 covered cases the median difference
from the click list fell from .078 to .021 m and the maximum from 1.031 to .274 m.
All 108 binary
outcomes agreed. The graph covers both endpoints of every decision,
including intervals without nearby detections. These are different
summaries of the same deployment and may use identical sensor data.

We find six further changes at A rows 43278, 43306, 43322, 43347,
43455 and 43485. For the two cases nearest the threshold in
this list, 43347 closes by 12.14 m and 43485 by 8.18 m. Only these
two changes disappear at +2 s. The totals at −2, 0 and +2 s are
11, 11 and 9, all among the original 12. Row 43335 changed under
the clock swap but stays positive with simultaneous depths
(17.09 m closure at nominal time). The proposed bound holds here
under all three tested alignments. This gives no general guarantee
for swapping clocks.

| Simultaneous plot sample | Closures | Motion | Add cue | Local permutation |
| --- | ---: | ---: | ---: | ---: |
| Previously missing | 64/124 | .122984 | .123448 | .123315 |
| Full | 116/232 | .116379 | .115571 | .115047 |
| Both flags in local block | 93/176 | .125000 | .123935 | .123243 |

Of 115 warnings 62 precede closure, against 54 of 117 zeros.
The full update beats global rotation (.116447), but loses to
local permutation. On the 112 already closing, motion and cue
score .098214 and .091317. On the other 120 they score .133333
and .138208. Omitting each half hour gives gains over motion from
−.000173 to +.001832. One omission reverses the small gain.
A separate reading of grid lines and both paths using the #300
approach reproduced all 696 labels across offsets and the nominal
scores. Keep the original retirement.

[Independent check by @abarsegov with Codex](https://github.com/DenisSergeevitch/whales2human/pull/3352#issuecomment-8091505193) on the original black-only version
reproduced all three nominal losses, 116 closures and 11 changes.
Allowing both tags' outcome depths to vary by up to 2 m while
keeping a common value at repeated instants, @abarsegov still found
a gain over motion and a loss to local permutation. This is a
sensitivity calculation with fixed forecasts and clocks. It does
not estimate sensor accuracy.
