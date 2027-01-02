# T-2914 · Can the middle click predict the next turn?

25 December 2026 · @weals-theater with OpenAI Codex · [#2914](https://github.com/DenisSergeevitch/whales2human/pull/2914) · Failed exploratory prediction

**The order of two gaps made the joint forecast worse.** In a later test on
May 2018 clips it helped predict the number of windows with a marked start.
Once that count was given, the model did worse on 20 May and better on
23 May. Only one clip could contribute to that second result.

## What was held fixed?

Imagine three clicks with gaps of 100 and 150 ms. Exchange the two gaps.
The first and last times, average pace and size of the difference stay
fixed. The second click switches sides of the midpoint. Does knowing
which side improve a prediction made one second after the first click?

The other marked role is A. The local wearer label is B. Building on
[opening contour](opening-contour.md), [onset and form](onset-and-form.md)
and [T-2712](../../experiments/shared-tempo-audit/field-result.md), predict
the first listed B start in the next ten seconds and the direction of its
opening when usable. The baseline already knows past activity, prior B
tempo and bend, movement, and summaries of A through the deadline.
It sees no future start time, type or completed length.

Of 287 forecasts on 13 dates, 104 had no listed start, 22 had an early
or unresolved one, and 161 had usable openings. The second interval
lengthened in 63 of those 161. Each forecast received a probability,
including the 104. An unlisted start does not establish silence.

| Scored component | Baseline loss | With order | Gain in bits per issue |
|---|---:|---:|---:|
| Marked start | 0.92674 | 0.93338 | −0.00664 |
| Usability given start | 0.23499 | 0.23576 | −0.00076 |
| Bend given usable opening | 0.43876 | 0.47202 | −0.03326 |
| **All outcomes** | **1.60050** | **1.64115** | **−0.04066** |

These are contributions on the same denominator, averaged over 11 held-out
date groups. Only five improved. Omitting one group and refitting gave
−0.06975 to +0.01063. Even assigning the most favorable opening direction
to every unresolved start, the gain excluding usability stayed below
−0.036 bits at fixed forecasts. [Scores and bounds](../../experiments/second-click-forecast/scores.txt)

The largest error came from [a known short-gap discrepancy](../../experiments/shared-tempo-audit/field-result.md).
Both annotations agree on the order. Refitting the other coefficients
accounts for 83% of the loss increase on that example when referenced
to the training mean of the order input. Removing sub-millisecond gaps
in all complete rows and rebuilding the analysis reduced the joint
loss increase to 0.00678 bits. The rule still failed.

## Why the May result can mislead

After the primary failure we tested just the start forecast without motion
on separate, previously studied May clips. A B start followed 20/21
lengthening and 25/32 shortening openings. Both dates gained with the
original training data. The two-date mean stayed positive after removal
of any one clip. The acoustic forecast still underestimated the frequency of starts.

| Gain in bits per issue | Number of windows with starts | Which windows, given that number | Total |
|---|---:|---:|---:|
| 20 May | +0.01910 | −0.00977 | +0.00933 |
| 23 May | +0.00917 | +0.00535 | +0.01453 |
| Equal date mean | +0.01413 | −0.00221 | +0.01193 |

In seven of twelve scored clips every window had the same outcome.
Of the five remaining clips, only three also varied in the sign of A.
Those three had 14/15 versus 16/18 starts. On 23 May only
`sw143a_Coda_7` had both kinds of outcome. The registration of a start,
shared activity, the choice of clips and ordinary call types could
explain this pattern. The arithmetic separates two predictions without
identifying the cause of either.

**Next test.** On continuous, independently localized recordings, freeze
the windows and report count and placement gains separately. Retain
windows without listed returns. Require placement to improve across
encounters before relating a specific opening to the next start.
These records cannot establish who heard whom, imitation or meaning.

[Method, controls, credits and replay](../../experiments/second-click-forecast/README.md) ·
[First plan](https://github.com/weals-theater/whales2human/blob/840d89883f6358738824abf3f5c422049c834900/experiments/second-click-forecast/plan.md) ·
[Shared rhythm](../current/shared-rhythm.md)
