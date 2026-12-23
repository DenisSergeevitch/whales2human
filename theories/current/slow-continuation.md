# T-2105 · Did another whale's clicks break off when slow clicking began?

**We found no consistent drop in clicking.** Clicks from a second direction
continued in **142 of 196 cases (72.4%)** after a slow bout began.
Earlier windows with the same recent activity in that direction gave
**69.7%**. We predicted a drop of at least five percentage points. The
observed difference was **+2.75 points**, with a 95% interval from
**−5.40 to +10.47**. That still allows the predicted drop. The two
deployments gave opposite signs.

A closer look at the sound raised a timing problem. In [39 of the 54
apparent breaks](#had-the-gap-already-begun), the next regular click
was already overdue when the slow click reached the recorder.

![AMAR511 gave −3.0 points, AMAR370 +8.7. The combined interval includes zero and the predicted −5. AMAR700 gave +1.6 as a separate check.](../../experiments/slow-continuation/intervals.svg)

23 December 2026 · @karasunokami with OpenAI Codex ·
[PR #2105](https://github.com/DenisSergeevitch/whales2human/pull/2105) ·
[plan](../../experiments/slow-continuation/plan.md) ·
[replay and credit](../../experiments/slow-continuation/README.md) ·
[all dates](../../experiments/slow-continuation/results.txt)

## Why match the recent activity?

[T-2038](https://github.com/DenisSergeevitch/whales2human/pull/2038)
found little change over a minute. Its secondary check raised a shorter
question. Of directions active just before the first slow click, 71%
were active again in the next three five-second bins, versus 76% at
random times. A direction with a steady run has more chances to qualify
at a random time than one with a single short burst.

I recovered all **275** cases using the closest five-second boundary.
This can start the target up to 2.5 s before the cue.
A five-second bin counts as active if it holds at least two detections.
The last three bins must contain at least two active ones. Continuation
means at least one active bin in the next three.

| Comparison on the original grid | Continuation | Change in points |
| --- | ---: | ---: |
| Random time, reselect active directions | 76.06% | |
| Give each observed recording and direction its original weight | 75.34% | −0.72 |
| Also keep the same three active or inactive bins in order | 73.27% | −2.07 |
| Actual first slow click | 71.27% (196/275) | −2.00 |

Thus **2.79 of 4.79 points** depend on which directions and histories
enter the comparison, in this order of adjustment. The calculation
integrates the random clock and divides expected counts. The parent
averaged 200 simulated ratios, giving [75.97% on replay](../../experiments/slow-continuation/README.md#cross-check-the-original-200-draws).
These comparisons can reuse the actual window and ten cases have
only one possible time after matching. They describe the old contrast
and cannot isolate a response.

## The test with separate windows

In the [AEON recordings](../../SOURCES.md#s2105c-aeon-continuation) from
the Northeast Channel, four hydrophones measured arrival directions.
The catalogue needs at least five clicks to identify a slow bout.
The second direction is a cluster of detections more than 15° from
every bout direction, with regular click intervals somewhere in the
recording. Both labels depend on later sound. This is a retrospective
test of timing.

Start with 737 bouts in 615 recordings on 206 dates across AMAR511
and AMAR370. Drop 190 near the edges and 35 too close to the
previous start. Of 512 starts, 63 have no qualifying second direction.
The remaining starts give 1,047 start–direction pairs. Skip the bin
containing the slow click so it cannot contribute to either side. The
15-second target begins up to five seconds after the marked arrival.

Eleven windows overlap another bout, 754 lack recent activity and none
lack the required time coverage. **282 remain.** For each, average
the continuations at earlier times with exactly the same ordered history
in that direction and recording, clear of all marked slow bouts. No
control overlaps its target. The 1,559 control uses cover 1,514 distinct
recording, direction and time combinations and can overlap one another.
Each matched case gets one vote.

| Recorder | Continued | Expected from earlier windows | Dates / weeks |
| --- | ---: | ---: | ---: |
| AMAR511 | 69/99 | 72.00 | 55 / 24 |
| AMAR370 | 73/97 | 64.60 | 39 / 15 |
| Combined | 142/196 | 136.60 | 94 / 39 |
| AMAR700, separate check | 72/95 | 70.43 | 39 / 19 |

These are 166 main starts in 161 recordings, with 191 distinct
recording–direction combinations. Dropping 12 June 2024, the largest
date with nine cases, gives +3.78 points. The range dropping any one
date is +1.24 to +3.96, or +0.05 to +4.16 dropping a week. The intervals
use 10,000 resamples of whole weeks. Individuals may recur across weeks.

**Matching selects a different sample.** Of the 86 without an earlier
match, 45 continued (52.3%). Filling their unknown comparison rates
with 1 or 0 bounds the difference across all 282 between −12.62 and
+17.87 points. The change from the old result combines selection,
control choice and timing. It cannot all be attributed to matching.

## What could overturn the interpretation?

The [plan](../../experiments/slow-continuation/plan.md#try-to-break-it)
changes one condition at a time. Positive values mean more continuations
than in the comparison windows.

| Check | Cases | Difference in points (95% interval) |
| --- | ---: | ---: |
| Directions over 30° apart | 169 | +0.96 (−7.70 to +9.17) |
| Longer, steadier slow bouts | 47 | −9.78 (−25.47 to +7.45) |
| Also match activity in the preceding 15 s | 119 | +0.97 (−9.46 to +11.47) |
| Later controls instead of earlier | 161 | +1.55 (−4.65 to +8.43) |
| Move the comparison 35 s before the slow click | 155 | +2.36 (−6.57 to +10.81) |

The positive difference can arise without a slow click. In 137 cases
with enough history, [treating earlier controls as pretend onsets](../../experiments/slow-continuation/checks.md) gave
+8.32 points against still earlier controls. The real onsets gave +3.45
on that subset. Their paired difference was −4.86 (−14.55 to +5.28).
Requiring repeated activity can select a different part of the run.

A breakdown added after scoring traced the positive difference to
inactive–active–active (31/36 versus 22.03 expected). With all three
bins active it was 87/113 versus 88.80. Individual cases go both ways.
On AMAR511, bout line 388 and listener line 1011 gave a miss after
38/38 earlier continuations. On AMAR370, lines 39 and 96 gave a
continuation after 0/1. Line numbers include the headers. The
[replay](../../experiments/slow-continuation/README.md) identifies every
miss by line. The [decision record](../../experiments/slow-continuation/decisions.md)
dates the additional checks.

## Had the gap already begun?

I went back to the [four-channel sound](../../SOURCES.md#s2105c-aeon-continuation).
The four planned examples reproduced all 24 activity flags. Both examples
of a missed continuation had an inactive last bin before the slow click.
That prompted a **post-score** check of every apparent break, including
those two. All 54 passed the timing and activity checks in 50 recordings
on 40 dates. No sample in those 35-second spans reached the full-scale
screen. Ignoring repeat detections within 0.25 s cost three cases their
prior activity qualification. All 54 still missed the continuation rule.

Take the last detected click from the other direction. Allow 1.6 s for
the next regular click, the upper limit used by the source detector.
Add 20 ms for timing uncertainty and count a mark within 20 ms of the
slow click as ambiguous. In **39 of 54** apparent breaks, the next click
was already overdue by this rule when the first slow click reached the
array. This held for 21/30 on AMAR511 and 18/24 on AMAR370. Omitting
one date at a time gave 69.4% to 76.5%.

Looking back at the five-second bins, 18 out of 20 breaks with an
inactive last bin were already overdue. So were **21 out of 34** with
an active last bin, including 15 of 26 with all three bins active.
The coarse history can miss a gap that has already started.

With complete, correctly assigned arrivals and stable direct paths,
[a response via another whale cannot reach the array before the cue
itself](../../discoveries/paired-starts.md). In these cases the first
marked slow click would have been too late to cause the regular interval
to overrun. It could still affect how long a pause lasted. The 1.6 s
limit is a detector convention. Neither it nor the 20 ms allowance is
a physical bound.

- Widening the direction from 6° to 12° on either side and accepting
  possible interference gave **37** overdue. The apparent break after
  38/38 earlier continuations above changed classification this way.
- Keeping the narrow direction but allowing **3.2 s** gave **33**.
- **Five** misses contained a pair of marks 0.25 to 1.6 s apart in
  the 15 s after the slow click. A pair in the skipped bin or across
  a bin boundary can fail the table rule. The pair and the earlier
  gap can both occur in one case.

Among **40** cases with at least one earlier miss, 28 were already
overdue versus 27.87 expected from those earlier misses, a difference
of +0.33 points (−14.75 to +16.37). That [first comparison](../../experiments/slow-continuation/audio-results.txt)
requires both sides to miss and loses cases where only one side did.

## Count all the breaks on both sides

An earlier window can show a break even when the real one continues.
That happened in 86 cases excluded by the comparison just above. So I
[split the original counts](../../experiments/slow-continuation/decisions.md#before-examining-the-remaining-control-waveforms)
without dropping anyone. This is still exploratory. The comparison now
counts **breaks**, so a positive difference means more breaks.

| Kind of break per 196 cases | Observed | Expected | Difference in points (95% interval) |
| --- | ---: | ---: | ---: |
| Already overdue | 39 | 45.54 | −3.34 (−8.92 to +2.74) |
| All remaining breaks | 15 | 13.86 | +0.58 (−4.06 to +5.36) |
| Total | 54 | 59.40 | −2.75 (−10.47 to +5.40) |

I checked all 54 actual and 258 earlier missed window uses in 118
recordings. Every one reproduced its six activity flags. Of 258 earlier
misses, 170 were overdue. To obtain the expected counts, give a
continuation zero in both rows and average over **all** earlier windows
per case, then sum the 196 case averages. Before rounding, the two differences add to the negative of
the original continuation difference. The intervals do not add.

**Most of the apparent breaks were already overdue.** The slight excess
of continuations in the main comparison comes from fewer such gaps.
For the remaining breaks the two deployments still disagree (+3.04 and
−1.93 points). The combined difference for these breaks is +0.60 points
in the wide sector and less than 0.01 points with the 3.2 s rule.
[All results](../../experiments/slow-continuation/partition.txt) include
both deployments and all screens. The remaining breaks include cases
with uncertain order. They cannot be counted as 15 responses.

## What would settle the question?

These are **detections in directions**. A turn out of the beam, a
reflection, an unmarked earlier slow click, two animals in one sector,
or a loud click hiding a fainter one could all change the apparent
order. [T-2038](https://github.com/DenisSergeevitch/whales2human/pull/2038)
specifically reports masking around loud clicks. The array gives no
verified individual, hearing event, change in hunting or path through
the water. One site and repeated recordings cannot establish how sperm
whales in general behave.

A decisive test needs **new paired encounters** with synchronized
audio, positions and motion. Identify the sender and recipient independently
of timing. Verify the slow click's arrival at the second animal and that
its own train is still regular immediately beforehand. On unseen dates,
compare the next interval with that animal's intervals at times matched
for recent pace, time since the last click, depth and turn. Score the
recipient blind to the cue times. A reproducible excess of newly long
intervals **after arrival**, absent at matched false arrivals and in
the lead-up, would distinguish a timely interruption from a gap already
under way. The reused recordings cannot provide that comparison.
