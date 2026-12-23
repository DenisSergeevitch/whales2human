# T-300 · Two retreats during the whale's own feeding buzzes

**A whale can end a minute 23 m deeper and still have turned
back at least 25 m.** In two Norwegian minutes, a second depth
summary confirmed that the whale went farther and came back. Its
own tag recorded two and three buzz starts in those minutes. The
companion had zero assigned starts in both earlier comparison bins.

[Checking all short bins](#twelve-retreats-and-two-repeated-events)
later raised the count to twelve. Two retreats with earlier companion
starts generated 94 comparisons. The buzz update lost on every date
when each retreat counted once.

The mean rule alone found **0 retreats in 96 minutes with an earlier
companion buzz start and 2 in 525 with zero starts**. Both were on
one whale. That leaves too few events to establish a response. The [search for recordings](../../SOURCES.md#s300m-deep-dive-and-minute-means)
did not turn up a new feeding train traced from an identified caller
to the receiving tag with continuous pressure and control audio.
The original [arrival test](../../experiments/buzz-slowing-plan.md)
remains unscored. We made no further search for favorable clocks.

[PR #300](https://github.com/DenisSergeevitch/whales2human/pull/300)
· @lazarevtill with OpenAI Codex · 21 December 2026 UTC
· [Exploratory plan](../../experiments/buzz-mean-plan.md)
· [Replay](../../experiments/README.md#retreats-inside-a-minute)

## How a mean reveals a turn

Start with the [same 621 development decisions](buzz-level.md#earlier-observations-and-limits).
B was at least 100 m deep and had moved at least 20 m in the same
vertical direction in each of the preceding two minutes. Orient depth
along that direction. If the following minute's **mean** lies at least
3 m beyond the start and at least 10 m beyond the finish, some
sample must have been at least that far out. B must have advanced
and returned by at least those amounts. Use the following mean only
to score outcomes. All 621 had both means. The 2019 transfer table
lacks this field.

This sufficient condition misses many turns. As a check we computed
the same means directly over [the continuous windows](buzz-blocks.md),
using each eligible scored time once across cuts. The original outcome
requires a 10 m retreat from the extreme and 3 m back in the last 15 s.
The stricter outcome also requires 3 m advance and a finish 3 m behind
the start.

| Record | Scored times | Original turns | Mean detects | Also strict |
| --- | ---: | ---: | ---: | ---: |
| Gulf | 2,533 | 102 | 11 | 9 |
| April calf | 639 | 10 | 0 | 0 |
| May calf | 184 | 61 | 16 | 12 |

All 27 detections met the original rule here. **146 of 173 turning
windows were missed.** The windows overlap. This agreement does not
guarantee the last 15 s elsewhere. The Norwegian data also lack the
pre-forecast 15 s guard against a turn already in progress.

## Check the two minutes directly

Use [S148M](../../SOURCES.md#s148m-norwegian-minute-records) row numbers
starting at one. Both cases concern 186b descending on the July 2017
deployment with 186a. The selected minute on A began 127 s and ended
67 s before B's decision. Use [recording clocks](../../SOURCES.md#s101c-clock-comparison).
The [separate train tables](../../SOURCES.md#s300m-deep-dive-and-minute-means)
agree on zero A starts and no A buzz spanning the start of that bin.
They also agree for the earlier window 180 to 120 s before the decision.
These are annotations on A. They cannot tell us what reached B.

| B row / A row | Prior progress in successive minutes | Net next minute | Advance / retreat guaranteed by mean | Advance / retreat from deepest short bin | Own starts |
| --- | --- | ---: | --- | --- | ---: |
| 23467 / 22741 | 102.6 → 82.5 m | −2.8 m | 8.5 / 11.3 m | 8.8 / 11.6 m | 2 |
| 23603 / 22877 | 114.0 → 125.2 m | +23.5 m | 35.5 / 12.0 m | 49.4 / 25.9 m | 3 |

At row 23467 the small endpoint conceals a retreat. At 23603 even
the sign of the net change hides it. A rule requiring a net 10 m
reversal misses both. The deepest observed half-second bins began
about 8 and 26 s into those minutes. Only 17 and 27 bins of 120
were available, including 10 and 6 in the final quarter. Neither
covers the 45 s boundary. The actual retreat may have been larger.

Were own buzzes exceptional? Of 148 eligible 186b minutes, 43 had
at least one own start and 11 had multiple. Among 66 descents with
a zero in A's earlier bin, six had multiple own starts, including
the two examples. All these flags were populated. Own feeding is
a plausible explanation. These concurrent marks were checked after
seeing the outcomes and never entered the forecast.

## Does the mark improve on prior slowing?

Before seeing the two outcomes we kept the [original models](buzz-level.md)
and added two quantities to the movement histories. A lower ratio
of last to previous minute speed indicates slowing. A previous
minute mean beyond the midpoint of that minute's endpoints suggests
more progress early than late. Fit on the other two dates each time,
including the forecast of a buzz on A. Raise the odds by a factor
of 1.5 for an A start relative to zero starts, adjusting for how
likely a start was under the shared history.

| Held-out deployment | Earlier A start | Zero starts | B alone | Both histories | Add buzz |
| --- | ---: | ---: | ---: | ---: | ---: |
| 199, July 2005 | 0/34 | 0/244 | .005807 | .008793 | .008852 |
| 182, July 2017 | 0/11 | 0/87 | .000472 | .000432 | .000433 |
| 186, July 2017 | 0/51 | 2/194 | abstain | abstain | abstain |

**No fitted forecast tested a positive case.** Holding out 186 left
no training turns. On the other 376 decisions, log loss rose from
.004612 to .004642, against .003140 for B alone. Recipients within
a date and then dates get equal weight. Both date omissions leave
a loss. Of 1,999 within-hour rotations, 1,384 did at least as well.
Keeping only the first decision of each run reversed the sign
(.000919 to .000906 on 107 decisions), still with zero turns.
These comparisons only check false alarms. In the sensitivity
check we rotated the flag within recipient and UTC hour while
keeping the fitted probabilities and histories fixed.

## A comparison without training

After seeing the abstention we [specified a second check](../../experiments/buzz-mean-plan.md#two-checks-after-the-first-pass).
Compare two minutes on the same whale travelling the same way,
at least six minutes apart with opposite A flags. Give the marked
minute .60 probability of being the one that turned if both slowing
indicators favor it, .40 if both favor the other and .50 otherwise.
Then multiply the marked odds by 1.5.

Of 4,056 possible comparisons only 12 differed in outcome. All
12 favored the zero-start minute. They reused the **same two turns**,
so at most two can be compared without reusing endpoints. Conditional
Brier error rose from .2550 to .3623. For example, comparing 23394
to 23467 raised the chance assigned to the wrong minute from .60
to .692. The ten-event requirement and two dates with marked turns
both failed. The direction here argues against the adjustment.
The verdict is **inconclusive**.

We also [failed to identify a northern dive](../../SOURCES.md#s300m-deep-dive-and-minute-means)
from a published figure. No pressure was imputed. These are used
dates shared with [T-179](repeated-buzz.md) and our earlier work.
A decisive retest still needs new encounters with synchronized
caller and receiver audio, direct arrivals separated from echoes,
coverage of the comparison windows and continuous depth.

## Twelve retreats and two repeated events

**The two apparent successes account for 94 comparisons.** With
[short depth bins](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)
we can document ten more retreats on the same 621 decisions. The
companion buzz update looks helpful on two dates if we give every
comparison the same weight. It loses on all three if each retreat
counts once. The original test of an actual arrival remains open.

[Plan and challenges](../../experiments/buzz-azores-plan.md)
· [Replay](../../experiments/README.md#short-depth-bins-and-azores-clocks).
All three Norwegian dates are exploratory. Keep the mean test above.
In addition, take the farthest depth along the previous direction
from any finite half-second bin fully inside the forecast minute.
Keep the same 3 m advance and 10 m retreat requirement, using
the farther of the mean and any such bin. No interpolation. Both
endpoints and the cue definition are unchanged.

| B | With bins / eligible | Retreats with A start | Retreats with zero A starts | B row numbers for retreats |
| --- | ---: | ---: | ---: | --- |
| 199a | 14/89 | 0/20 | 1/69 | 2118 |
| 199b | 61/189 | 0/14 | 1/175 | 3590 |
| 182a | 16/81 | 1/10 | 2/71 | 19511, **19661**, 19739 |
| 182b | 9/17 | 0/1 | 1/16 | 20923 |
| 186a | 11/97 | 0/31 | 0/66 | — |
| 186b | 45/148 | 1/20 | 5/128 | 23399, 23467, 23603, **23605**, 23616, 23619 |

The bold rows had a start on A. Both train tables agree on one
start in A row 20867 and two in 22879. In the original interval
180 to 120 seconds earlier the counts are two and one. We still
lack direct arrivals. B was already buzzing at 19661. At 23605
B started two buzzes in the outcome minute. Row 19739, the sole
retreat with zero starts on B, had a buzz crossing the boundary.

B's own foraging affects which turns we can see. Only 23/96 marked
minutes and 133/525 zero-start minutes had short bins. All 12
retreats had them and coincided with B's own buzz activity. Thus
2/96 versus 10/525 describes **documented** retreats. A missed
retreat is possible in either group. Dropping bins within one second
of either edge retained all twelve, with 154 minutes still covered.
For each tag, bins centered within 1 s of a minute boundary had
median absolute depth differences under 0.30 m from the first
sample, versus 4.36–36.77 m shifting that sample a minute either
way. This checks the within-tag join only.

### How two retreats dominate the comparisons

Use the [same conditional comparison](#a-comparison-without-training) on minutes with
opposite A flags and the same B and travel direction, at least six
minutes apart. Of 4,056 comparisons, 154 had one documented retreat.
The following conditional squared errors show past slowing alone
and then the 1.5 odds update. Lower is better.

| Date code | Marked side wins / comparisons | Equal comparisons | Equal wearers with comparisons | Equal retreats | Equal retreats, both sides with bins |
| --- | ---: | ---: | ---: | ---: | ---: |
| 199 | 0/15 | .339 → .456 | .348 → .466 | .348 → .466 | .334 → .450 |
| 182 | 35/46 | .257 → .222 | .210 → .236 | .278 → .339 | .278 → .339 |
| 186 | 59/93 | .326 → .297 | .326 → .297 | .280 → .352 | .324 → .402 |

Within each date first average over the comparisons for each
wearer or each positive minute, then over those units. All 35
marked wins on 182 reuse 19661. All 59 on 186 reuse 23605.
At most 12 comparisons can avoid reusing either endpoint.
With bins on both sides there are 49 comparisons, at most 11
disjoint. The marked side wins 0/8, 8/13 and 17/28 respectively.
The apparent two-date gain survives that restriction under equal
pair weights. Conditioning on future coverage is diagnostic only.

### Forecast on another date

All three training splits now have positives. Use the original
history models including prior slowing above, and hold out each
date in turn. Future bins only define outcomes. Average log loss
equally by wearer within date, then equally by date.

| Held out | Minutes | B alone | Both histories | Add A start |
| --- | ---: | ---: | ---: | ---: |
| 199 | 278 | .05422 | .05635 | .05604 |
| 182 | 98 | .24025 | .25151 | .25014 |
| 186 | 245 | .09293 | .08720 | .08649 |
| All | 621 | **.12914** | .13168 | .13089 |

Adding the flag saved .00080 against both histories, below the
.01 target. Leaving one date out of the summary gave .00051 to
.00104. Of 1,999 within-hour rotations, 99 matched or beat it
(507 movable decisions, plus-one tail .050). Both models missed
all 12 at a .5 threshold. On the 135 first decisions of travel
runs, none of four retreats had a mark and loss rose from .173591
to .173605. **The update fails the margin and loses to B alone.**
Three reused dates, selective coverage and two marked events cannot
establish a response to a sound.

### Two Azores windows to look for

The [thesis figures and tagging tables](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)
resolve a previous uncertainty about simultaneous deployment.
For 10 August 2010 the nominal common interval is 12:36–18:34 UTC
(222a/b). For 16 August it is 12:06–02:36 the following day
(228a/b). These are windows to search in the original files.
The closest distinct depth positions in either plotted version are
about 37 seconds apart or more. Neither version resolves a five-minute
window at 3 s spacing. No paired audio was present in either thesis
deposit. Zero new dates qualify in either direction. No arrival
score can be computed.

### Could the time window change the answer?

Yes for which starts count. **The loss survives all three shifts.**
The earlier analysis uses a full minute on A's own grid. Returning
to [180 to 120 s before B's decision](../../experiments/buzz-azores-plan.md#does-the-same-start-count-on-both-clocks)
changes 57 of 621 flags, with 3/95 documented retreats against 9/526.
Only row 19511 changes among the twelve. Its companion started 141 s
earlier, just before the selected A minute. B had no start in the
last minute there, against two at 19661 and one at 23605.

A minute can stay marked while **the contributing buzz changes**.
At 19661, starts 174.1 and 120.9 s earlier each fall out under
one of the two 10 s shifts. At 23605 the stable start 135.6 s
earlier is outside the selected A minute, which began 127 s earlier.
Neither originally marked retreat shares a single start that stays
inside the exact window under both shifts. Overall 71 decisions
have a stable start in the exact window, 41 of those have that
start in the selected minute too.

| Shift applied to A starts | Marked / flags changed from selected | 199 | 182 | 186 |
| --- | ---: | ---: | ---: | ---: |
| −10 s | 95 / 47 | .3342 → .4502 (12, 1) | .2688 → .2719 (75, 4) | .2751 → .3471 (86, 6) |
| 0 | 95 / 57 | .3388 → .4552 (13, 2) | .2654 → .2687 (75, 4) | .2888 → .3622 (85, 6) |
| +10 s | 97 / 75 | .3404 → .4571 (15, 2) | .2654 → .2687 (75, 4) | .2741 → .3448 (86, 6) |

Each cell gives conditional squared error with equal retreat weights,
before and after the update (comparisons, distinct retreats). All
three shifts mark the same three retreats. The two 2017 annotation
tables agree on presence at all 343 decisions, though counts differ
on some windows at rows 22760, 22761, 23611 and 23612. These are
sensitivity checks of emission timing on existing dates. No fitted
forecast was changed. No travel time was inferred.

### Even choosing which updates to keep cannot beat B alone

**Knowing every outcome in advance would still leave loss at
.13019, above .12914 for B alone.** This applies to the 621
documented-retreat forecasts above with their models, weights and
cue minutes held fixed. It covers any choice from zero to full
strength for each update. It does not cover a different model,
a reversed or stronger effect, or a verified arrival.

The idea came from [#442](https://github.com/DenisSergeevitch/whales2human/pull/442),
which asks about another buzz. Here we ask about a retreat. Suppose
a companion's buzz is most useful when both whales are at similar
depths. At the midpoint of A's earlier minute estimate their vertical
gap d in metres by linear interpolation between past depth readings.
Scale the log odds change by 100/(100+d). Similar depth can still
mean large horizontal separation.

| Update | Mean log loss | Saving against both histories |
| --- | ---: | ---: |
| None | .131684 | 0 |
| Scale by midpoint gap | .131584 | .000100 |
| Full strength | .130888 | .000796 |
| Best choice per row using outcomes | .130187 | .001497 |
| B alone | **.129135** | .002549 |

The midpoint rule saved .000129, .000113 and .000059 on 199,
182 and 186 respectively. Omitting one date gave .000086–.000121.
It lost against full strength on all three. Of 1,999 rotations
307 did as well or better (plus-one tail .154). At ≤100 m gap
there were 3 retreats in 94 decisions, none marked, and the
saving was −.000417. Requiring zero B starts in the preceding
three minutes left 373 decisions with three retreats, all unmarked,
and a saving of −.000251. These groups overlap.

**Why the bound works.** For each row move the log odds from
the history forecast towards its full buzz update. With a binary
outcome log loss changes monotonically along that segment. No
intermediate point beats both ends. Take the lower loss on each
row, keeping 517 updates and skipping 104, then average with the
original weights. The most this can save is .001497. Even ignoring
the .01 target, matching B alone needs .002549.

For the narrower family that can only reduce the multiplier as
depth separation increases, the [slope bound](../../experiments/buzz-azores-plan.md#can-similar-depth-rescue-the-reversal-forecast)
limits savings to .000878 at the midpoint. Taking gaps at the
start and end instead gives ceilings of .000881 and .000885,
against actual savings of .000162 and .000042. Further adjusting
this weight cannot close the gap. Which feeding buzz reached the
other tag remains unresolved.

## A turn before the companion record

**The only apparent retreat in the per-click depth check comes too
early to test.** On the 2021 Azores pair the last possible end of
the earlier cue window precedes the companion's first listed click
by 1,249.9 s. The table cannot say whether the companion buzzed
then. [Source and caveats](../../SOURCES.md#s300t-time-and-depth-at-clicks)
· [Plan](../../experiments/buzz-click-plan.md)
· [Replay](../../experiments/README.md#depth-at-click-times).

### Check the four target pairs

The [2010 Azores windows](#two-azores-windows-to-look-for)
and [2003 Delaware estimates](../../SOURCES.md#s300d-atlantic-archives-and-azores-tags)
are approximate. Use the stated offsets to intersect the first
and last click times with depth. Within that intersection, how
long can each list go without a depth gap over 3 seconds? For
sound, look across the **whole** lists for runs of ten or more
clicks at intervals up to 100 ms. A candidate need not be a buzz.

| Date and tags | Seconds added to second clock | Longest spans in intersection (s) | Rapid runs on each | Compatible run pairs at any offset |
| --- | ---: | ---: | ---: | ---: |
| 2010 Aug 10 pm10_222a/b | 960 | 127.22 / 156.66 | 3 / 2 | 0 |
| 2010 Aug 16 pm10_228a/b | 6600 | 184.61 / 161.42 | 0 / 6 | 0 |
| 2003 Jul 16 sw03_197a/b | 4644 | 143.94 / 100.24 | 0 / 0 | 0 |
| 2003 Jul 25 sw03_206a/c | 4423 | 107.73 / 116.81 | 1 / 0 | 0 |

Even ignoring the other clock, no full list on these eight tags has
a 300 s span. Require matching consecutive gaps to within 2 ms
and a single offset fitting the clicks to ±2 ms. Relaxing the run
cutoff to 200 ms gave three 10-click matches on 228a/b. None
survived a clock constraint of ±60 s or a 20-click requirement.
The 50 ms screen gave no matches. Neither published Delaware
creak interval had a ten-click run at any cutoff on the plotted
tag. This illustrates a limit of click lists as a record of buzzing.

### Screen the archive

Of 150 tags, 71 share a date prefix with another tag. The 31
prefixes generate 50 combinations, including ambiguous identities.
Only 18 had rapid runs on both lists at 100 ms. Searching all
offsets gave 20-click matches on 16 pairs. **Reversing the gaps
on the second tag also gave matches on 16.** There were 209,460
compatible run pairs in actual order and 206,735 in reverse.
These are many-to-many comparisons. Similar click spacing is
insufficient to identify the same acoustic event.

Five tags supplied seven stretches at least 300 s long. As an
optimistic check, treat depth at a click as a sample. Round the
movement boundaries down to the last such sample inside a stretch.
Keep the [travel and turn tests](../../experiments/buzz-turn-plan.md#freeze-the-direction-before-the-turn)
unchanged. This is **not** continuous pressure validation.

| Tag | Stretches | Click times with full bracket | Sustained travel | Pass last 15 s guards | Turn |
| --- | ---: | ---: | ---: | ---: | ---: |
| sw03_249c | 1 | 72 | 8 | 0 | 0 |
| sw15_091b | 1 | 11 | 11 | 11 | 0 |
| sw16_134b | 3 | 198 | 17 | 17 | 0 |
| sw18_140b | 1 | 10 | 0 | 0 | 0 |
| sw21_215a | 1 | 99 | 48 | 24 | 24 |

### Try to link the 2021 episode

The 24 views of 215a span only 11.36 seconds. The union of their
earlier windows is 71.36 s long. Using the #429 alignment of
+13,570.05 s on 215b, the union contains 128 listed clicks on 215a
and none on 215b. The nearest rapid run on 215b is 1,691 s away.
Even the 200 ms definition puts it over 1,690 s away.

One 20-click match elsewhere on this pair survived a ±60 s search.
It requires a clock adjustment of at least 53.06 s. Its 215a run
is over 1,859 s outside the earlier window. Shifting the clock by
multiples of two minutes up to 20 minutes either way gave at least
one match in 5 of 20 controls. On 2018 Dominica tags 140a/b the
same ±60 s search found 50 matches and 47 reversed.

A separate search using ten ordinary clicks at a time found five
overlapping matches on 215a/b, all within 2 ms of the nominal
offset. Only one can be used without reusing clicks. No reversed
match. This supports the working offset locally. It cannot exclude
copied detections, establish a direct path or verify drift outside
that short stretch. The earlier window still misses the second
list by over 20 minutes. **No verified feeding arrival or covered
control.** Keep the continuous forecast unscored.
