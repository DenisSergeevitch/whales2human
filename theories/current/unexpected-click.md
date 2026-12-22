# T02 · Does a surprising gap change the other voice's activity?

**An overdue mark predicted fewer clicks in the second series on
the 2014–16 recordings. Most such marks were ordinary-looking
endings.** When we restricted the comparison to cases where another
click was highly expected, the difference reversed. The May 2018
comparison also went the other way. No verified skipped click
was available. A speed-up failed to predict more clicks. Too few
slowdowns could be compared.

@artkruglov with OpenAI Codex · [#1534](https://github.com/DenisSergeevitch/whales2human/pull/1534)
· [Shared rhythm](shared-rhythm.md) · [Plan before comparison](https://github.com/artkruglov/whales2human/blob/8d6da9a550529bacf38b197e298d9e7707187169/experiments/unexpected-click-plan.md)
· [Later checks](../../experiments/unexpected-click-checks.md) · [Reproduce](../../experiments/README.md#an-unexpected-click-during-overlap)

## Three predictions

A coda is a series of clicks. When two codas overlap, call the
earlier voice A and the later one B. [#1513](https://github.com/DenisSergeevitch/whales2human/pull/1513)
tested copying the latest interval. [#519](../failed/overdue-beat.md)
tested alignment to projected beats. [#874](../failed/rhythm-disruption.md)
tested movement across changes in openings. Here B can continue or
stop. Count how many more clicks of that same B series are marked
in a fixed 350 ms window, including zero.

At each A click from the third onward (time p), estimate the next
interval P from similar openings on other dates. Let G be A's last
interval. Wait until p + 1.6 P, called D. If A's very next mark
in this series comes before D, classify its interval.

- **Fast** means at least 20% shorter than both P and G.
- **Slow** means at least 20% longer than both P and G.
- **Overdue** means no further mark before D. The series could
  have ended or a weak click could have gone unmarked.
- An ordinary comparison is within 10% of P. Ignore other changes.

Measure B from D + 50 ms up to but excluding D + 400 ms. P predicts
the timing of a continuation *if one occurs*. It says nothing about
whether there should be another click. That distinction turns out to
matter here. The intervals refer to one recorder, with no identified
listener or known travel time to it.

| A event | Matched positions | A/B pairs | Dates | B clicks | Ordinary | Prediction |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Fast | 36 | 36 | 6 | 0.947 | 1.164 | More, failed |
| Slow | 14 | 8 | 3 | 0.700 | 0.889 | Fewer, inconclusive |
| Overdue | 461 | 433 | 12 | 0.685 | 0.917 | Fewer, passed on these marks |

Each position has a control on the same tag. Average within each
exposed pair of series, then by date, giving each date equal weight.
Require 20 pairs on five dates spanning both halves, at least 0.1
click in the predicted direction, positive differences in both halves
and under each date deletion, and one-sided exact date sign flips
at most .05/3 for three predictions. All dates had been studied.

**Fast.** B made 0.217 fewer clicks. Four early dates gave −0.451
and two later dates +0.250 (only four later matches). All date
deletions gave fewer, from −0.361 to −0.061. The predicted gain
was matched or exceeded by 56/64 flips. Retire this speed-up rule.

**Slow.** One date supplied 11 of 14 comparisons. Only one comparison
came from a later date. The shortfall was 0.189 clicks (4/8 flips)
and vanished on removing 2 March 2015. The sample failed the minimum.

**Overdue.** On nine of 12 dates B made fewer clicks. The shortfall
was 0.241 early and 0.218 later. Removing one date gave 0.162 to
0.277 fewer, with 55/4,096 flips as large as observed (0.0134).
Date flips assume exchangeable signs. They cannot remove shared
endings or make these dates independent biological replications.

| Date | Matched overdue positions | Exposed pairs | B clicks | Ordinary |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5 | 4 | 1.125 | 1.375 |
| 2014-04-24 | 3 | 3 | 0.333 | 0.667 |
| 2014-04-29 | 4 | 4 | 0.000 | 0.250 |
| 2015-03-02 | 228 | 202 | 0.592 | 0.874 |
| 2015-03-19 | 13 | 13 | 0.846 | 1.231 |
| 2015-03-26 | 79 | 79 | 0.557 | 0.570 |
| 2015-03-31 | 74 | 74 | 0.649 | 0.824 |
| 2015-04-01 | 11 | 11 | 0.545 | 0.455 |
| 2015-04-07 | 0 | 0 | — | — |
| 2015-04-10 | 19 | 19 | 1.105 | 0.842 |
| 2016-04-12 | 7 | 6 | 1.000 | 0.917 |
| 2016-04-24 | 0 | 0 | — | — |
| 2016-05-12 | 17 | 17 | 0.471 | 1.000 |
| 2016-05-13 | 1 | 1 | 1.000 | 2.000 |

## Was another click expected?

**Post hoc challenge.** Of 461 overdue positions, A had ended at
414. At the other 47 A resumed (42 pairs on four dates). The
resumed group gave 1.015 vs 1.262 B clicks. Removing a single date
could reverse that difference. The endings gave 0.667 vs 0.909.

Include endings when looking up similar openings. In the 21 nearest
examples, how often was another A click marked before this deadline?
For overdue positions the mean fraction was **10.3%** vs **86.6%**
for ordinary controls. Both figures use the same pair and date
weights. They describe the reference library, not what a whale knew.

- Require at least 80% expected continuation among at least ten
  neighbors. Only 36 overdue positions in 33 pairs on four dates
  qualified. B gave **1.125 vs 0.991**. Of these, 32 positions came
  from 2 March. The 30 where A resumed gave 1.027 vs 1.360 on three
  dates. The direction is unstable.
- Rematch with identical A click number and continuation fractions
  within 0.10. This gave 1.117 vs 1.223 in 68 comparisons, with
  0.088 fewer B clicks already in the preceding window. For the 29
  high-expectation comparisons, 1.156 vs 1.042. Also requiring the
  same ordered roles left 22 comparisons overall on two dates.
- On 2 March at S19A lines 520–521 (header included), the fifth A
  click projected 161.93 ms. Only 2 of 21 similar prefixes predicted
  a continuation before D. A ended. B gave zero vs two after the
  ordinary gap on lines 1144–1145. The earlier roles differ. At lines
  471–472 all neighbors predicted a continuation. A took 67.46 ms
  against 40.60 expected. Even though this was overdue, it was
  *shorter* than A's previous 100.25 ms. B gave one vs two for
  lines 52–53. This is a timing error with a return.


## Could B have been changing already?

In the 350 ms ending at p, exposed minus control counts were
+0.098 for fast, zero for slow and +0.007 for overdue. In the
overdue comparison, B made **more** clicks between p and D (1.381
vs 1.213), including 0.646 vs 0.593 before 0.8 P had elapsed.
A fixed window can capture a difference in phase or a common
closing pattern.

B's last mark was at or before p in 3.0% vs 2.6%, and before D
in 35.9% vs 28.7%. Requiring both B rows to continue to D or later
left 235 comparisons with 1.083 vs 1.379 clicks after the deadline.
This selects on future behavior. In 64 comparisons both B rows had
a complete interval starting in the scoring window. Relative to B's
last gap at p, these intervals shortened by 154 vs 150 ms. In ten
fast comparisons the changes were −217 vs −231 ms and in six slow
ones +2 vs −50 ms. None of these subsets identifies a response.

| Sensitivity for overdue | Matches | B clicks | Ordinary |
| --- | ---: | ---: | ---: |
| Window starts at D | 461 | 0.962 | 1.164 |
| Window starts 100 ms later than D | 461 | 0.497 | 0.662 |
| No coverage screen | 467 | 0.695 | 0.904 |
| No repeated rows | 206 | 0.781 | 0.913 |
| Same section | 304 | 0.572 | 0.786 |
| Wider matching | 570 | 0.579 | 0.751 |
| First eligible tag name per date | 386 | 0.969 | 1.164 |
| Strict labels and separation | 294 | 0.868 | 0.989 |
| Shift B earlier 50 ms | 453 | 0.551 | 0.787 |
| Shift B later 50 ms | 414 | 0.811 | 0.960 |
| Require five exposed pairs per date | 448 | 0.721 | 0.839 |

Pooling positions gave 0.629 vs 0.813. Moving B within original
adjacent pairs by −50 ms lost 220 candidates and added 209 across
classes. At +50 ms the counts were 208 and 52. This is a timing
sensitivity check. Clock error, filtering delays and the path to B
are unknown. Strict screening drops missing focal flags, conflicting
role-1 credits at another tag, A and B clicks within 2 ms and
third series intersecting A's start through the scoring boundary.

Of 734 eligible pair views, 40 had possible copies on another tag
that day. Require unique mutual matches of both series (same click
counts, all intervals within 2 ms), preserving order and overlap.
Only four views of two exchanges had complementary, undisputed
focal credits. None supplied a matched exposure. Timing similarity
alone cannot verify identities. Roles are local, echoes or masking
can change the marks and individuals can recur across dates.

For B credited as focal with no dispute, we checked the 23
[Jacobs et al. S06 files](../../SOURCES.md#s06-depth-and-posture)
with the [earlier clocks and buffers](../failed/own-start.md).
For the 51 overdue comparisons with both traces, median RMS
change of consecutive three-axis acceleration samples over the
second before A began was .0134 vs .0138 and before p .0194 vs
.0202. With the latter within a factor of 1.5, 25 matches gave
0.125 fewer B clicks after D and 0.157 fewer already before p.
Just two matched positions each had both traces for fast and slow.
These signals may include vocal movement. Sampling at 10 or
12.5 Hz and uncertain attachment limit the interpretation.

## Did any A series actually skip a beat?

Search every valid series, including those without a marked B.
For a gap of 1.8 to 2.2 P, require the two preceding intervals
and the following interval all within 20% of P.

| Source | Roughly double | Steady before | Also has a following interval | Rhythm recovered |
| --- | ---: | ---: | ---: | ---: |
| S19A | 246 | 14 | 3 | 0 |
| S01 | 174 | 12 | 1 | 0 |
| S81A | 246 | 14 | 3 | 0 |
| S04 | 41 | 3 | 1 | 0 |

For [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings)
we also checked the audio. Of 41 double gaps, 37 had local peak
support at both ends. None had another marked click within 8 ms
of the expected slot. Two had a peak at the slot vs two 24 ms
earlier and three 24 ms later. Of four double gaps in eligible
overlaps, all on 23 May 2018, only sw143a clip 7 row 4 had a peak
at the slot. The +24 ms control also had one there. Peaks cannot
separate a missed annotation, another animal and a genuine skip.

Use 60 kHz mono samples and peak absolute first difference within
±4 ms, requiring no clipping in that window and at least three
times the median peak at offsets ±16 to ±56 ms by 8 ms. This local
check cannot clear entire series of [clipping concerns](../../experiments/id-overlap.md).

## Sampling and replay

[Assayag et al. and DSWP S19A](../../SOURCES.md#s19a-retagged-deployment)
contributed 3,933 series in 235 sections. Among 14,314 positions
in valid series, 888 had no following series, 5,267 failed role
or validity checks, 5,362 failed onset order or ties, 71 already
had a third start and 896 lacked B history. B must have started
before p and made two or more clicks by p, the latest within 350 ms.
Of 1,830 remaining positions, 42 lacked a mark reaching the right
boundary of follow-up within REC. Among 1,788 positions on 21 tags,
46 fast, 30 slow and 795 overdue positions could seek a control
among 572 ordinary ones. Set aside 345 other changes.

Use the 21 closest openings by Euclidean distance on log intervals
at the same position, breaking ties by source line. Predict their
median continuation, using all if fewer and G if none. Train on
the [first seven dates](../../experiments/README.md#which-recordings-count)
above, excluding the entire scored date. No later B click enters
matching. Full-row quality checks and coverage are retrospective.

Require equal B click number, A positions within one, P and B's
last interval within a factor of 1.5 and B's last click ages within
100 ms. Minimize the sum of absolute log ratios of P, G and B's
last interval, absolute A position difference and age difference
divided by 100 ms. No shared row within a comparison. Fast, slow
and overdue used 30, 9 and 195 distinct control positions. One
was used 29 times. The disjoint check greedily removes all used
rows within each class. Wider matching allows two A positions,
a factor of two and 200 ms. Roles and sections may differ in the
main comparison. All views of a day stay together.

[Sharma et al., CETI and DSWP S01](../../SOURCES.md#s01-dominica-dialogues)
gave 468 overdue comparisons, 0.700 vs 0.953 clicks. [Gero and DSWP
S81A](../../SOURCES.md#s81a-april-annotations) reproduced the
primary counts. Both are overlapping views. Never pool them.

For S04, check all 30 May sheets and audio lengths (847 marks).
Omit sw140b 19, 21 and 26 as repeated views (89 rows). Among
167 positions, 39 matched overdue cases gave **1.141 vs 1.014**
over two dates. Removing 140b 27 and 143a 8 left 24 comparisons,
1.136 vs 1.114. Fast gave 0.727 vs 1.409 in 12 comparisons.
The sole slow match tied at one click. Nonfocal can pool animals.
[Remote S62R](../../SOURCES.md#s62r-remote-codas) has 1,184 anonymous
marks in 33 clips. The 1,501 [WhAM S07 clips](../../SOURCES.md#s07-wham-clips)
also lack the required role histories. The [coverage audit](yield-turn.md#which-recordings-could-answer-this)
explains other exclusions.

Codex implemented the analysis and a second calculation from the
same CSVs. It verified all candidate classes, matches, scores and
the continuation contrast. Clean replay reproduced the private
event log and output byte for byte. The additional counts showing
where the recovery test lost cases did not change any outcome.

**Next test.** On new synchronized recordings, predict continuation
and timing separately before each event. Match only highly expected
continuations with the same two localized sources, movement and
earlier rhythm. Check the predicted slot on multiple receivers
and require a return to the original rhythm. Then measure B's
change relative to its own earlier behavior after the latest
plausible arrival.
