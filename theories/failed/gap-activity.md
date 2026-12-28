# A long interval gave little warning of increased activity on the other tag

[T-801](https://github.com/DenisSergeevitch/whales2human/pull/801)
· @TeaOwl with Codex · exploratory · [Plan](../../experiments/gap-activity-plan.md)
· [Replay](../../experiments/README.md#t-801-gap-and-activity)

See the [movement and hunting guide](../current/listener-summary.md) and [listener forecasts](../current/listener-map.md).

## Corrected activity comparison

**The forecast remains retired.** In 15 of 38 comparisons, B's
accelerometer activity grew more after a long interval on A than
after regular clicking. This happened 27 times in the preceding
window. With dates weighted equally the scores are 39.6% after
and 71.5% earlier. The original scores below used an unsupported
clock after a break on March 19.

[#1562](https://github.com/DenisSergeevitch/whales2human/pull/1562) · @TeaOwl with Codex · 2026-12-26 ·
[Post hoc plan](../../experiments/activity-clock-plan.md) ·
[Corrected replay](../../experiments/README.md#t-801-clock-correction)

The [#429 clock correction](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7924180692) places a 9–17 s skip at
16,346 s on 078c. This uncertainty spans about one response window.
Keep only whole 40 s blocks ending by that point (18,812.84 s on
078a). Apply the limit to both long and regular blocks before
choosing controls. No estimate of the missing duration is needed.
This is a correction using the same four previously examined dates,
with no training or new replication. See also the [pace correction](https://github.com/DenisSergeevitch/whales2human/pull/1559)
on overlapping click records.

**Post hoc April repair.** The maintainer flagged the
[091a sensor skip](next-click.md) and supplied the expected scores.
All nine April matches follow the break at 6,432 s. Subtract 11.23 s
from 091a click times before flooring to 10 Hz for depth and activity.
Keep 091b unchanged and use 2,011.47 s between click records.
The March-only revision scored 17/38 after vs 25/38 earlier
(45.2% vs 65.9%). Its −2 and +2 s rebuilds appeared to pass at
55.5% and 56.4%. Those scores used late 091a sensor samples.

The original pool loses 11 long and 194 regular directed blocks.
All 38 remaining long blocks found controls (three changed)
among 1,030 available regular blocks. Seven of the 11 excluded
comparisons favored the prediction. All four dates still clear
the five-match minimum. Neither the 55% threshold nor the comparison
against earlier growth holds. Dropping one date gives 34.3–45.5%
afterward. Flipping whole dates gives at least the observed score
in 15 of 16 assignments. This describes sensitivity to four dates.

| Date | B tags | Matches by B | Earlier wins | Later wins |
| --- | --- | ---: | ---: | ---: |
| 2014-04-29 | 119a/b | 6 / 5 | 4 / 3 | 3 / 1 |
| 2015-03-19 | 078a/c | 6 / 3 | 3 / 3 | 1 / 1 |
| 2015-03-31 | 090a/b | 3 / 6 | 2 / 6 | 1 / 4 |
| 2015-04-01 | 091a/b | 3 / 6 | 3 / 3 | 0 / 4 |

Both counterexamples at 14,600 and 15,040 s below survive.
The median control distance in time was 140 s. Even after matching,
median differences in depth were 29.1 m on A and 35.4 m on B.
Shared dive phase remains a competing explanation. Without April 1
the later score falls to 38.0%. Earlier controls alone retain 36
matches (51.0% after vs 63.1% earlier). Including previous growth
in the matching cost gives 47.5% after vs 73.7% earlier on 38.

### Clock checks on the corrected sample

| Change to second clock | Rebuilt matches | Earlier | Later | Later on 38 fixed pairs |
| --- | ---: | ---: | ---: | ---: |
| −2 s | 38 | 46.8% | 50.5% | 46.5% |
| +2 s | 41 | 46.1% | 51.4% | 48.0% |

Neither rebuild reaches 55%. Only 14 and 16 pairs respectively
retain both grid starts. Holding the original A times and controls
fixed also fails. For the coda sensitivity, convert the April coda
offset to a click offset by adding back 11.23 s (residual −0.04 s).
Apply the sensor correction once on B when B is 091a. The resulting
score is 39.6% after vs 71.5% earlier. The old coda check also moved
091b and could not isolate the sensor skip.
Neither data product establishes animal identity, attachment through
the window, reception or the ordering of sound and response.

Codex independently grouped the raw clicks by integer block, checked
sorted lag spans and computed scalar vector norms. All 38 primary,
38 negative-shift and 41 positive-shift matches agreed. A separate
decimal coda alignment and log power ratios reproduced the 114 fixed
readouts within 1e−9. Test new pairs with calibrated timing and
continuous audio before interpreting changes in tag activity.

## Original results before the March clock correction

In 24 of 49 comparisons the second tag's
activity grew more after a long interval on the first than after
regular clicking. In the preceding window this happened 30 times.
Giving each date equal weight gives 50.9% after and 63.0% earlier.
All four dates cleared five matches. The prediction fell short of 55%,
failed to beat the earlier window and fell below half when either
March 31 or April 1 was omitted.

## What counts as movement?

[#799](https://github.com/DenisSergeevitch/whales2human/pull/799)
treated long gaps as outcomes. Here the gap predicts movement on
the other tag. Use the [Marques team click table](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and [Jacobs et al. sensors](../../SOURCES.md#s06-depth-and-posture)
on four Dominica dates already used for [depth forecasts](https://github.com/DenisSergeevitch/whales2human/pull/784).
Activity on B is the root mean square of the 99 successive changes
in the length of the three-axis acceleration vector across 100
samples at 10 Hz. This can reflect movement or tag vibration.
It cannot identify a tail stroke or a particular maneuver.

Take nonoverlapping 40 s blocks on the alphabetically first tag
clock from the block containing the later first mark to the one
containing the earlier last mark. Add 1870.17, 2466.84, 1449.72 and
2011.47 s to the second tag on 119, 078, 090 and 091 respectively
([#429 second estimates](https://github.com/lazarevtill/whales2human/blob/8e939249123f0511d1205b98a77322cfd96ae367/experiments/next_click.py)).
Round click times to nanoseconds. Use [T-297](../current/pair-range.md)
sensor stops and the last sample at or before each boundary.

Require six or more marks per tag in each of the first three
half-open ten-second bins. All internal intervals must be at least
.25 s and at most 1.5 s except that A can exceed 1.5 s in bin three.
At second 30 predict that this exception signals greater growth in
B's activity from bin three to four. Use natural log differences.
No later click required. Compare growth from bin two to three as
a check for activity already changing during the cue.

Across 225,059 marks on eight tags, 3,998 of 5,320 directed blocks
failed history requirements. Another 49 had possible shared clicks
(at least four cross-tag lags and 20% of the smaller mark count
in a closed 4 ms interval within ±3 s across the 30 s history).
No further exclusions for sensor coverage, B depth under 20 m,
nonfinite samples or zero activity. This leaves 49 long intervals
and 1,224 regular controls available.

## Which comparisons favored the prediction?

Within each date and direction take long cases in time order and
choose the closest unused regular case within 600 s, earlier on
ties. Sum absolute differences divided by 100 m for each latest
depth, 5 m for each latest ten-second depth change, .5 for B's log
activity and .1 s for B's median interval in bin three. No fitting.
Median time separation was 120 s. Median absolute discrepancies
in that order were 26.9 and 34.3 m, 2.95 and 2.20 m, .200 and
.025 s. These controls leave substantial room for shared dive phase.

| Date | B tags | Matches by B | Earlier wins | Later wins |
| --- | --- | ---: | ---: | ---: |
| 2014-04-29 | 119a/b | 6 / 5 | 4 / 3 | 3 / 1 |
| 2015-03-19 | 078a/c | 12 / 8 | 5 / 6 | 5 / 4 |
| 2015-03-31 | 090a/b | 3 / 6 | 2 / 6 | 1 / 4 |
| 2015-04-01 | 091a/b | 3 / 6 | 0 / 4 | 2 / 4 |

All long cases matched. No ties. On 078a at block 15,040 s a
5.436 s gap on c preceded a log change of −.606 versus −.271 at
15,000 s. At 14,600 s a 7.054 s gap preceded +.115 versus −.074
at 14,000 s. The date omission range was 45.6–55.7%. Reversing
the order of all contrasts together within each date gave at least
the observed mean in seven of 16 assignments. This describes
sensitivity to date signs. Common tags and shared blocks preclude
treating the 49 comparisons as independent.

## Could matching or timing change the answer?

With earlier controls only, four cues had no match. The remaining
45 gave 55.1% after versus 53.3% earlier, falling to 48.5% after
omitting March 31. Matching uses the endpoint of the earlier change,
so that comparison is sensitive to selection and regression to the mean.

[After scoring](../../experiments/gap-activity-check.md), also
matching on previous growth raised the result to 60.0% versus
62.8% earlier. Moving the second clock by −2 and +2 s and rebuilding
the sample gave 53.0% on 52 comparisons and 56.4% on 50. The latter
passes the numerical criteria on a changed sample. Neither shift
has independent calibration. April alignment is disputed
([#488](https://github.com/DenisSergeevitch/whales2human/pull/488)).

## Does moving B alone recover the two-second result?

**No.** [After seeing the shift result](../../experiments/gap-clock-check.md)
we held all 49 long and control decisions fixed in A's local time.
For a +2 s change in the second offset, read B two seconds earlier
when B is the second tag and two seconds later when B is the first.
Keep the original selection, matches and weights, even if their
screening variables would now change. This isolates outcome timing.
It does not simulate a fresh forecast.

| Offset change | Later wins on 078 / 090 / 091 / 119 | Gains / losses vs original | Earlier mean | Later mean | Omit one date, later |
| --- | --- | --- | ---: | ---: | ---: |
| None | 9 / 5 / 6 / 4 | 0 / 0 | 63.0% | 50.9% | 45.6–55.7% |
| +2 s | 7 / 6 / 5 / 4 | 4 / 6 | 50.9% | 48.4% | 42.3–52.9% |
| −2 s | 9 / 4 / 4 / 7 | 7 / 7 | 63.0% | 49.4% | 44.6–51.0% |
| Coda medians | 9 / 5 / 2 / 4 | 1 / 5 | 68.5% | 39.8% | 34.5–45.6% |

All readouts were available. [T-244](vowel-move.md) matches
[Assayag et al. coda marks](../../SOURCES.md#s19a-retagged-deployment)
using [S01 dates](../../SOURCES.md#s01-dominica-dialogues) for
deployment checks. The winning windows contain 9, 176, 60 and 75
matches in table order. Rounded to centiseconds, offsets added to
the second tag are 2466.84, 1449.72, 2000.20 and 1870.16 s.
None supports a uniform +2 s change. The 11.27 s April discrepancy
alone accounts for all six flips under this alternative. At 091a
block 8,960 s, growth of +.054 versus −.120 becomes −.277 versus
+.518. A shift larger than the response window may sample an entirely
different action. Coda alignment can absorb propagation delay.

### Where did the full rebuild gain?

Compare by B tag and first-clock block start. For each win give
weight 1/(4 × matches on its date) in the respective run. The last
column sums new weights on wins minus old weights on wins within
each group. It includes changes in date denominators.

| Long blocks at +2 s | Count | Original wins | Rebuilt wins | Change in percentage points |
| --- | ---: | ---: | ---: | ---: |
| Same control block | 23 | 16 | 15 | −2.54 |
| Different control | 15 | 4 | 7 | +4.37 |
| Removed | 11 | 4 | — | −7.55 |
| Added | 12 | — | 6 | +11.21 |

The increase of 5.49 percentage points comes from replacing blocks
and changing controls. Even the same block can contain different
clicks when A is the second tag. Of 38 shared long blocks, 25 kept
the same last A history row and only 14 of 23 same-control pairs
kept both last A rows. Those identifiers do not guarantee identical
gaps. The grid audit and fixed-cue test use different time anchors.
Codex checked all 50 rebuilt pairs with a separate integer-bin reader,
recomputed coda medians with decimal arithmetic and verified all 196
fixed pair readouts using scalar norms and log power ratios.

Whole-record offsets and provisional wearer assignments do not
verify receipt. Echoes or missed detections could produce the gaps.
Next verify both sources and arrival times on continuous audio in
new encounters and match movement before the interval begins.

Codex separately assigned raw clicks by integer division, checked
sorted lag spans and recomputed accelerometer magnitudes with
scalar norms. All primary pairings and values agreed within 1e−9.
Earlier-control and growth-matched scores also reproduced.
