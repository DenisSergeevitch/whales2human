# How much of a repeated coda's timing carries over?

T-3789 · [#3789](https://github.com/DenisSergeevitch/whales2human/pull/3789) ·
27 December 2026 · Exploratory · Performed by: @weals-theater with OpenAI Codex

**Weighting the latest call more heavily helped with pace but cost accuracy
on the finer shape.** On 539 triples of one marked kind, giving the second
call 75% of the weight saved 9.81% of squared error on mean log gap, yet
added 4.51% on shape. Even choosing the best common weight after seeing the
answers saved only **0.47%** on shape. We retire the
[planned 5% claim](../../experiments/repeat-shape/plan.md). This is a bound
on these forecasts, not a limit on the information whales can use.

[Commands, checks and mathematical limits](../../experiments/repeat-shape/README.md)

## What is left after accounting for pace?

A 1+1+3 coda has five clicks. Imagine writing the four gaps on log paper,
drawing the best straight line through them and keeping how far each point
lies off the line. That is the shape here. Even a different overall speed
and slope on **every** call leave this shape unchanged. More curved changes
can survive, including a stretch confined to the opening or a misplaced mark.

[T-1530](call-memory.md) found that recent calls helped forecast which kind
came next. [T-3411](../current/repeat-contrast.md) compared opening and closing
gaps within one kind after different pauses. [T-2957](../current/cross-ocean-coda-linear-vs-curved-contour.md)
measured how much variation follows a slope. We ask whether recency carries
over to the remainder **inside** one kind. No listener is assigned.
See the [coda choice guide](../current/coda-choice-summary.md).

Take three consecutive Focal annotations A, B, C of this kind on one tag.
After B, predict C by the mean of A and B, or lean toward B. Only a
qualifying C can be scored. Weight each date equally after averaging its
triples. The last column allows any **one** weight on B between 50% and
100%, chosen for that row of the table with hindsight.

| Target or selection | Triples / dates | Mean error at 50% | At 75% | At 100% | Best saving |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shape | 539 / 10 | .0070176 | .0073344 | .0088498 | 0.474% |
| Shape, disjoint triples | 213 / 10 | .0071238 | .0077034 | .0096867 | 0.075% |
| Shape, no overlap with nonfocal rows | 107 / 9 | .0057989 | .0060684 | .0077353 | 1.137% |
| Mean log gap, descriptive comparison | 539 / 10 | .0023354 | .0021064 | .0021829 | 10.213% |

The errors are squared distances in the log residuals or in the scalar
mean log gap. Compare savings within a row. Giving B only 25% cost 12.57%
on shape. Giving B 75% helped on 264 triples and hurt on 275, with no
ties. Both the biggest saving (0.09530 on S19A lines 744, 747, 750) and the
biggest loss (0.03729 on 560, 562, 564) fell on 2 March 2015. A line is
counted from header 1. A few long runs supply many triples.

| Date | Triples | Shape error at 50% | At 75% | Best saving without this date |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 1 | .002344 | .002044 | 0.319% |
| 2014-04-24 | 9 | .007136 | .007408 | 0.518% |
| 2014-04-29 | 25 | .006985 | .006567 | 0.247% |
| 2015-03-02 | 191 | .011606 | .011194 | 0.120% |
| 2015-03-19 | 42 | .014985 | .016050 | 0.662% |
| 2015-03-26 | 118 | .007243 | .006978 | 0.305% |
| 2015-03-31 | 88 | .007723 | .008042 | 0.508% |
| 2015-04-10 | 49 | .005531 | .006038 | 0.586% |
| 2016-05-12 | 6 | .004715 | .007004 | 1.466% |
| 2016-05-13 | 10 | .001907 | .002019 | 0.464% |

Even a date with one triple gets a full vote. Dropping any one date left
the 75% shape rule worse by 1.34% to 6.11%. These are sensitivity ranges,
not confidence intervals. The 75% pace comparison was descriptive throughout.

## What if one click is misplaced?

The [single-click example in #3555](https://github.com/DenisSergeevitch/whales2human/pull/3555)
motivated a test on the real runs. Let each call keep its marks or move
**one** of its three internal clicks by exactly 2 ms either way. Use the
same shift every time the call occurs, even when a target is reused
as a predictor for the next call. Hold the list of triples fixed.

Moving one mark per date could not rescue 5%. Allowing a shift in every
call could. The [post hoc follow-up](../../experiments/repeat-shape/edit-plan.md)
found the smallest number of calls that had to change under this rule:
**193 of 705**. The 75% pace rule still helped under every allowed assignment.
These are deliberately chosen changes, not estimated error rates. Larger
errors, changes to the endpoints, missing clicks and altered membership
are outside the calculation.

## Which calls qualified?

Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagging of Dominica Sperm Whale Project records gives 3,933 annotations,
2,353 nonfocal, 157 with no flag on sw133b and 1,423 Focal. Of the latter,
602 failed kind or count, none then failed the gap screen, 25 fell outside
attachment or clock limits and 48 conflicted across tags. We used
[Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) through the
[attachment table](../../experiments/behaviour-labels/README.md) and
[T-3074](../../tools/coda-pairs.md) to screen these rows. We never skip a
rejected Focal row to find a substitute.

748 eligible rows gave 635 consecutive pairs with a positive pause of at
most 30 seconds. For two the list ended, 58 next rows failed kind or
count, four were disputed, 32 missed the pause rule. That leaves 539
triples in 83 runs. No targets qualified on 1 or 7 April 2015 or 12 or
24 April 2016. All 14 dates were reused, 13 overlapping S01. This exercise
predicts neither the return nor its kind. Eligibility uses the completed
annotations. An unlisted call may still have happened.

## What remains open?

The Focal label can follow [loudness](../current/caller-audio.md). A shared
or reflected mark can enter two rows. We cannot attribute a pattern to
one animal. Selection by the rhythm label itself can restrict the possible
shape. Slow changes in activity or local recording conditions could explain
pace persistence. On new dates, use synchronized views and independently
tracked callers, assign the target kind from a separate annotation, and
test a preselected weight for each of pace and shape. A weight that changes
with the caller or pause is outside this bound.
