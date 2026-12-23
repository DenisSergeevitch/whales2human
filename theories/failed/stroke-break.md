# T-1144 · Will the second whale return to its earlier stroke rate?

**Retire the forecast.** Once a whale's tail stroke count had changed,
a feeding buzz on the other tag was supposed to predict that the count
would stay away from its earlier value for another minute. Adding the
buzz made the forecast worse in three of four Norwegian tag pairs.
The smallest sample supplied the entire average improvement.

@SergeyRolich with Codex · [#1144](https://github.com/DenisSergeevitch/whales2human/pull/1144)
· [T01](../current/dive-intention.md) · [plan 4bc8c31](../../experiments/stroke-break-plan.md)
· [replay](../../experiments/README.md#t-1144-stroke-count-return)

## What the forecast knew

The [3S field team and Wensveen et al.](../../SOURCES.md#s160w-norway-2019-paired-tags)
recorded distinct wearers in these experiments. We used the team's
wearer assignments and baseline mask, excluding [double deployments](two-tags.md).
These are the same experiments as [#414](stroke-reversal.md),
[#483](stroke-range.md) and [#906](far-edge.md). This exploratory
question differs because reversing a trend can still leave B far
from its earlier rate. Overshooting by more than one counts as away.

At each minute boundary on B, find A's latest minute ending at least
60 seconds earlier (66.2–113.8 s observed). Use the median stroke
count in B's last three complete minutes before A's minute began.
Require B's most recent completed count at least three from that
median. Both tags must be at least 100 m deep at their respective
boundaries. Score whether B's next minute ends up more than one
stroke from the median. This conditions on change already underway.
It cannot test whether the buzz started the change.

Hold out each entire experiment in turn. The [plan](../../experiments/stroke-break-plan.md)
lists the dates and features. Both logistic models use training-only
standardization and summed negative log likelihood plus five times
squared slopes. They see both animals' depth, movement, stroke and
earlier feeding histories via [#179](repeated-buzz.md), plus the gap
and recent deviations. One estimates staying away, the other estimates
the probability q of a buzz start on A. Multiply the first model's
odds by 1.5 raised to (start flag minus q). Zero means no marked
start and allows ongoing clicks. A shared prey patch, prior sonar
exposure or dive phase could still explain both records.

## Minutes away / eligible and mean squared probability error

| Experiment | Buzz start | Explicit zero | History | With buzz |
| --- | ---: | ---: | ---: | ---: |
| 1 | 69/111 | 90/136 | .245257 | .246816 |
| 3 | 18/23 | 55/74 | .153004 | .153765 |
| 8 | 48/68 | 47/64 | .174482 | .175724 |
| 9 | 24/34 | 34/42 | .151090 | .145525 |
| Pooled counts, equal-pair errors | 159/236 | 226/316 | .180958 | .180457 |

All pairs met the support rule. The gain of .000501 missed .001.
Dropping experiments 1, 3, 8 or 9 from the scored average gives
+.001187, +.000921, +.001082 or −.001187. Minutes overlap.
Four experiments give little precision about new encounters.
Rotating the cue residual within B and UTC hour gave mean −.001178,
95th percentile +.000727 and 79/999 gains at least as large.
This checks local timing only. Hour blocks may cross different activities.

Of 8,774 candidate boundaries, exclude in order 3,422 outside clock
overlap, 1,208 lacking B history or baseline coverage, 218 lacking
A history or coverage, 1,910 shallow, one missing reference window,
and 1,463 small changes. All 552 had follow-up in both cue classes.
At B row 30052 on 241b, A row 28712 raised the prediction from .462
to .542 but B returned. At 245a row 33625, A row 32989 raised it
from .604 to .682 with the same miss (R row names).

## Attempts to break the result

- Shifting A by −20 or +20 seconds and rebuilding gave −.000964
  on 549 and +.000097 on 555. Of 548 shared decisions per shift,
  111 and 110 changed cue rows, 18 and 25 crossed probability .5
  after refitting. No shared outcome changed. These are stress tests,
  with no measured drift or propagation bound.
- Restricting scores to the first uninterrupted baseline on both tags
  gave +.000693 on 331. Where the last pre-cue count already differed
  from the reference by at least three, gain was −.002801 on 75,
  versus +.001132 on 477 others. Neither subset changes the verdict.
- Masking subsequent strokes and buzz flags changed zero nominal
  decisions. A forward join directly on R rows reproduced all 552
  labels and recomputed the four errors from saved probabilities.
  The first masking run stopped on read-only arrays. Copying them
  fixed the check. No rule or threshold changed.

Minute summaries cannot verify attachment throughout, distinguish
direct clicks from echoes or competing marks, bound filtering delay,
or show when B heard anything. All 552 remain unresolved for reception.
Next use new synchronized paired audio and accelerometry with verified
attachment, direct arrivals, individual stroke times and prey measurements.
