# T-663 Does stretching the final gap predict a change of caller?

**Inconclusive.** Only one date allows comparisons within the same
recording, caller and recent recipient activity. The ratio ranked
switches above repeats in five of nine comparisons. It improved the
planned movement and activity forecast on all four dates, but raised
average error after adding the previous turn to that forecast.

@TeaOwl with Codex · exploratory · [Plan](../../experiments/paired-ending-plan.md)
· [Replay](../../experiments/README.md#t-663-paired-endings).
We already knew the outcomes in [#647](https://github.com/DenisSergeevitch/whales2human/pull/647)
and the negative threshold result in [#20](https://github.com/DenisSergeevitch/whales2human/pull/20).
Here the cue needs no earlier paired call by B. These Dominica
Sperm Whale Project observations cannot supply independent replication.

## What can be compared?

At the last click on each tag take A as the credited wearer and B
as the other wearer. On B's tag divide the last inter-click gap by
the median of all preceding gaps. Predict that a larger ratio favors
B calling next. This includes three-click codas with one earlier gap.

Use [T-297](pair-range.md) with [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues),
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) for dates
and [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) v2 depths.
Among 3,840 rows the parent retains 152 directed links after matching
click count, intervals and recorder offset, requiring a unique pair,
one wearer credit and no competing click. Five lack a following link.
Another 43 fail the same-record constraint or the next start is outside
the window after the current ending through eight seconds from onset
on either clock. Drop 22 with an intervening annotated onset and six
without the required depth series. This leaves 76 cases in 19 paired
recording fragments. The two views count once. Complete patterns and
future follow-up select the sample retrospectively. Labels, echoes
and unmarked calls may change the apparent sequence. Missing marks
cannot establish silence and reception is unknown.

Compare every B-next case with every A-repeat in the same group.
Give half credit for a tie within 1e-9. Pool comparisons within
date then weight informative dates equally. Add restrictions in order.

| Group | Groups with both outcomes / all | Dates | Comparisons | Score | Placements at least as high |
| --- | ---: | ---: | ---: | ---: | ---: |
| Same two REC labels | 4/19 | 3 | 26 | .7917 | 141/1440 |
| Same A | 2/25 | 1 | 10 | .6000 | 15/35 |
| Same B activity (primary) | 2/27 | 1 | 9 | .5556 | 14/28 |
| Same click count too | 2/29 | 1 | 8 | .6250 | 9/21 |

Activity means at least one marked B wearer coda completed in its
recording over the last 30 seconds. The first row combines 9/9 on
April 29, 2014, 1/1 on March 31, 2015 and 6/16 on April 1, 2015.
The first two dates lose every comparison when caller direction
is held fixed. Dropping April 1 leaves none for the primary rule.
Three dates scoring at least .65 each were required.

The two primary groups have one switch among four and one repeat
among seven. Reassigning the minority outcome within each gives
4 times 7 placements including the original. With distinct ranks,
only a perfect ordering could meet the .05 tail requirement
(1/28 versus at least 2/28 for an imperfect ranking). These are
conditional counts. Repeated calls share histories and may not be
exchangeable. The nine comparisons use only eleven cues.

Both recorders give identical primary orderings. At S01 rows
2648/2739 a switch follows a ratio of .7363 on B. This beats
the repeat at 2647/2738 (.7313) but loses to 2645/2736 (.8426).
Both recorders put only 2474/2186 above the 1.5 threshold.
A repeated there. All primary binary comparisons tie.

## Forecast on held dates

Predict B next with ridge regression, training-only scaling, penalty
one and clipping to [0,1]. Use both depths at the last click and
their ten-second changes, both 30-second wearer counts, A click
count and duration. Add only the ratio measured on B. Hold out
every view of a date. Lower Brier scores are better.

| Date | B next / n | History | With ratio | With previous turn | With turn and ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 1/11 | .11672 | .08470 | .08294 | .05769 |
| 2015-03-19 | 0/2 | .04591 | .02395 | .00513 | .00135 |
| 2015-03-31 | 1/30 | .10945 | .10893 | .11012 | .14768 |
| 2015-04-01 | 20/33 | .43498 | .41799 | .24421 | .27222 |
| Equal dates | 22/76 pooled | .17677 | .15889 | .11060 | .11974 |

The frozen gain of .01787 exceeds .01 and remains .01316 to .02366
when omitting one score date. Always repeating gives .18258. The
[post-score checks](../../experiments/paired-ending-check.md) in the
last two columns add whether a previous directed link exists in that
fragment and whether B had that link. The ratio then costs .00913.
Simply predicting B if B had that previous link and A otherwise
gives .07652, versus .24702 for training prevalence. A run of alternating
credits can give that simple rule an advantage.

Measuring the ratio on A gives .15921. Replacing it with the mean
within recording and direction gives .16610, a retrospective check
using future cues. In 296 of 999 cyclic shifts within those groups
the gain reached the observed value (median .01606, 95th percentile
.02064). Excluding the sole ratio at least 1.5 and refitting saves
.02214 versus history. Removing a recording pair and refitting ranges
from a loss of .00321 without sw119a001_2890 and its partner to a gain
of .03430 without sw090a003_21380 and its partner. The original four
wins do not isolate the timing of a particular ending.

On independent, continuously annotated pairs, require both outcomes
for the same caller within several dates and compare against turn
history from the outset. Verify caller assignment independently of
the rhythm used to forecast.
