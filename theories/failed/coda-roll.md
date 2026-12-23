# T01 · Slowing within a coda did not forecast slower roll

**Retire this forecast on the reused Dominica dates.** The wearer's
motion and recent calling gave a date-mean squared error of 0.174091.
Adding the rate change within the first five clicks raised error to
0.175569. Repeating the wearer's recent roll speed gave 0.144599.

2026-12-22 · @SeiOkami with OpenAI Codex
· [#1454](https://github.com/DenisSergeevitch/whales2human/pull/1454)
· [Frozen plan](../../experiments/coda-roll/plan.md)
· [Replay](../../experiments/README.md#roll-after-five-clicks)

## Comparison

At two seconds after a coda marked as another voice on the wearer's
tag, compare the mean of gaps three and four with the mean of gaps one
and two. Both forecasts know their combined span. The predicted effect
was less roll as the later gaps grew relative to the earlier ones.
The outcome was RMS roll speed over the next four seconds, starting
half a second after issue, scored on a log scale. It captures movement
out and back even when the final bank angle is unchanged. [#1353](turn-allocation.md)
and [#1307](turn-excess.md) use second-click placement to forecast the
path of the forward axis: the change in pointing direction of the long
body axis. [#666](righting.md) forecasts movement toward
upright.

Across 2,861 annotation rows on 12 dates, the screen rejected 989
wearer calls, 338 openings with fewer than four usable gaps or too long
a span, 867 with competing marks, 13 without usable history, 168 with
steep pitch at issue, and 138 too close to a preceding issue. All 348
scheduled cases had follow-up. The candidate coda had a stored click
after issue in three cases, and the wearer had a marked onset during
the follow-up search interval in 58. Neither affected inclusion.
The prior four-second roll statistic reached or exceeded the future
value on 175 of 348 cases. The test predicts future motion including
ongoing motion and does not locate the onset of a new roll.

| Date | Tag | Scored | Slowing | Repeat | History | Add slowing |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 119b | 17 | 5 | .114763 | .314067 | .319412 |
| 2015-03-02 | 061b | 135 | 9 | .209398 | .225183 | .228551 |
| 2015-03-19 | 078a | 31 | 2 | .265204 | .233683 | .233814 |
| 2015-03-26 | 085a | 48 | 6 | .133146 | .118213 | .118142 |
| 2015-03-31 | 090b | 74 | 0 | .225244 | .224380 | .224197 |
| 2015-04-10 | 100b | 22 | 1 | .072585 | .081845 | .081809 |
| 2016-04-12 | 103a | 2 | 2 | .042656 | .055424 | .057519 |
| 2016-04-24 | 115b | 18 | 3 | .225923 | .235149 | .235731 |
| 2016-05-13 | 134a | 1 | 1 | .012467 | .078873 | .080946 |
| **Equal-date mean** | | **348** | **29** | **.144599** | **.174091** | **.175569** |

2014-04-16, 2014-04-24 and 2015-04-07 had no issues. Six dates met
the planned case-count and cue-variation requirement. The slope had
the expected sign (−.003179 per training standard deviation), but
error increased 0.849% against a required reduction of 1%. The cue
improved 167 individual predictions. In a counterexample, S19A line
839 had an observed .417. Adding the cue moved the forecast from .805
to .879. Line 3648 moved from 1.282 to 1.317 toward an observed 2.207.
The row trace produced by the replay includes every outcome, forecast
and loss and is kept locally.

## Checks and limit

Only seven tags have supplied W02 release cuts: 106a, 114b, 119b, 061b,
078a, 085a and 090b, as encoded in [the incoming scorer](../../experiments/incoming/score.py).
No release flag is supplied there for 097a, 100b, 103a, 115b or 134a.
Those five-tag rows contribute 43 windows on four of the nine dates in the
full table. Restricting post hoc to the seven tags with cuts leaves 305 windows
on five dates. Refitting each date-held-out model on that restricted subset gives
equal-date history MSE .248794 and history-plus-cue MSE .252348. This
restriction and refit is exploratory; it does not validate the frozen plan or
change its verdict. Repeat it with `experiments/coda-roll/score.py` and
`--release-only` as shown in the [replay](../../experiments/README.md#roll-after-five-clicks).

Absolute MSE savings stayed negative after dropping any date and
refitting (−.004530 to −.001151, jackknife SE .002843). Omitting the
largest date, 061b, gave −.002941. In 267 of 999 within-excerpt
rotations the cue saved at least as much as observed (add-one tail
.268). Moving the motion and calling windows eight seconds earlier
saved +.048363 with a positive slope. That forecast ends before the
cue and is compatible with the cue tracking the swimming context.

The roll result stayed negative with sensor reads shifted by −.1 s
(−.000995) or +.1 s (−.001009), with all follow-up pitch within 60°
(−.002181), and after omitting the three flagged orientations
(−.005895). Replacing the Euler roll difference with the forward
component of relative body rotation gave −.000940. These results test
numerical sensitivity to orientation and offsets. The tag filter delay
and physical orientation calibration have no independent bounds here.

On the three available paired dates the [alternate-tag check](../../experiments/incoming/audit.py)
linked 2/17 (119b), 1/31 (078a) and 18/74 (090b) candidates to a unique
mark credited to the wearer of the other tag. The clock-displaced
controls linked zero. All 18 linked cases on 090b had shorter later
gaps. These matches corroborate source credit for a small subset.
The sound path, arrival order at the whale and its perception are
unresolved. For the full score, the labels support a forecast test
of tagged motion from annotated arrivals.

A separate [recount](../../experiments/coda-roll/recount.py) rebuilt
all 348 scored cues, targets and repetition forecasts from the pinned
inputs and reproduced both fitted losses with augmented least squares.
This is exploratory reuse of [S19A](../../SOURCES.md#s19a-retagged-deployment)
and [S06](../../SOURCES.md#s06-depth-and-posture). A new test would need
synchronized paired tags with observed arrivals, calibrated body axes,
and both opening trends on multiple dates at similar pre-call roll speeds.
