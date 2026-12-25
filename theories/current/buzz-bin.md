# T-181 · One disputed minute reverses the result for a second whale

**The two archives agree on 2,624 of 2,626 minutes. Yet changing one
minute on 199a switches the forecast for 199b from a loss to a gain.**
The two releases summarize the same recordings differently. The
transfer remains inconclusive.

@TeaOwl with Codex · [#181](https://github.com/DenisSergeevitch/whales2human/pull/181)
· [Plan](../../experiments/buzz-bin-plan.md)
· [Replay](../../experiments/README.md#buzz-bin-comparison)

## One minute to inspect

In [Isojunno et al. S23](../../SOURCES.md#s23-norway-sonar-states)
CSV row 1796 (header is row 1), a buzz is marked on 199a at elapsed
34,500 s. In [Isojunno and Miller S101B](../../SOURCES.md#s101b-buzz-tables)
the retained series sw05_199a_100 started 27.9 s **before** this
minute and ended 14.8 s into it. No retained series started in it.
The preceding minute has a positive mark under both definitions.

Using [Table 1 relative offsets](../../SOURCES.md#s95t-norway-deployment-clocks),
that minute ended 88 s before the beginning of 199b's positive minute
at row 2755. Forecast two blank minutes at row 2756. Rows 2756 and
2757 are both zero under either coding. Starting at .200, the cue
moves the probability to .148 with the S23 mark or .248 with the
retained-start rule. Squared error falls from .725904 to .565504.
This one change saves .160400 / 32 = .0050125 on the 32 forecasts
for 199b. Their mean error goes from .213803 to .208791 against
.212050 for the same history forecast. The other discrepancy changes
none of those 32 results.

## What counts as a buzz?

The [S23 release](https://doi.org/10.5061/dryad.241m4) describes
presence. The study scored that presence by start time (see correction below).
S101B supplies filtered events. Compare by tag and elapsed
time in half-open minutes before joining whales. The overlap column
includes any retained event crossing into a bin.

| Tag | S23 minutes | S101B starts inside / total | Positive S23 | Minutes with starts | Minutes with overlap | S23 vs start mismatches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 199a | 1,054 | 126/143 | 116 | 114 | 135 | 2 |
| 199b | 799 | 191/201 | 161 | 161 | 179 | 0 |
| 199c | 773 | 216/242 | 154 | 154 | 160 | 0 |

Every retained start within these minutes falls in a flagged minute.
The other discrepancy, row 1792 on 199a, covers 34,260–34,320 s.
sw05_199a_96 started at 34,253.8 and ended at 34,311.4. Both
discrepancies thus include carry-in. But treating **all** overlaps
as positive gives 43 disagreements instead of two. On the 2,620
interior minutes the start comparison misses twice, versus 392 and
393 with starts shifted one bin earlier or later in the lookup.
The archive definitions are not interchangeable. This cannot tell us
whether filtering, boundaries or another annotation decision caused a
particular discrepancy. A blank minute cannot establish silence.

## Why can start records disagree?

**Correction to the field interpretation at [5433666](https://github.com/TeaOwl/whales2human/commit/5433666).**
The [S23 paper, p. 79](https://onlinelibrary.wiley.com/doi/pdfdirect/10.1890/15-0040#page=4)
says the minute indicator was based on buzz starts. I originally
relied on the broader archive description of presence. Both releases
encode starts. An ongoing event alone does not explain a positive
S23 flag. All earlier scores stand.

One possibility is that an annotator treats a renewed burst of fast
clicks as a new start while another retains one longer event. A
[second plan](https://github.com/TeaOwl/whales2human/commit/27f5477)
tested for the acoustic pattern inside the overlapping event. In the
[S101B](../../SOURCES.md#s101b-buzz-tables) rate table require two
bins above 5 Hz, then at some later point two consecutive bins at
most 5 Hz immediately followed by two above 5 Hz. The first renewed
fast bin must begin in the minute of interest. Use contiguous bins
within the same event. The 5 Hz reference comes from the
[acoustic methods](https://doi.org/10.3389/fevo.2018.00200).
Our two-bin criterion cannot reproduce an audit of amplitude and
spectrum from raw audio.

Both disputed minutes pass. In row 1792 the first fast bins begin at
34,282.91 and 34,289.91 seconds. In row 1796 the fast run begins
**0.31 seconds into the minute**. Rate bins 9262–9265 give 2, 2, 6,
26 Hz. This places a plausible second onset close enough to the
boundary that small timing differences matter. Of the 43 comparison
minutes with an ongoing event, no retained start and a zero S23 flag,
37 were scorable and none passed. Six lacked a complete test window.

### Other recordings

After seeing the trio, I [froze the same check](https://github.com/TeaOwl/whales2human/commit/4a230db)
on the other nine tags shared by S23 and S101B. I already knew
aggregate discrepancies. Across 7,302 minutes there were 19 S23-only
positives and one S101B-only start. Differences persisted on the
baseline subset (13/4,425) and in complete bins between the first
and last retained starts (19/7,227). Comparing the 7,280 bins with
both neighbors gave 20 mismatches versus 1,085 and 1,101 at offsets
of one minute. Six S23-only positives on sw09_141a had no overlapping
retained event. The remaining 13 could be tested for renewed rates.

Among minutes containing part of an earlier event and no retained
start, the counts below show rate signatures per scorable minute.
Each row with positive S23 flags is a different deployment date.

| Tag | S23 positive | S23 negative |
| --- | ---: | ---: |
| sw05_196a | 3/4 | 0/32 |
| sw09_142a | 1/1 | 2/7 |
| sw09_160a | 3/3 | 0/19 |
| sw10_147a | 3/4 | 0/17 |
| sw10_149a | 1/1 | 0/14 |
| Four others | 0/0 | 3/39 |
| Total | 11/13 | 5/128 |

Another 27 negatives lacked a complete window. All 13 positives had
at least 27 possible placements of the renewed fast pair, as many as
the shorter original example. Restricting negatives to that minimum
gave 4/49. Longer events still offer more chances. Rows 1134 and
7432 are positive without the pattern. Row 4614 shows the reverse.
A second implementation using event-to-minute indexing and a binary
sequence search reproduced the crosswalk and all 213 carry-only
screens across both samples, including unscorable minutes.

The direction held on all five informative dates. This supports a
link between internal rate changes and differences in start labels.
It does not identify the original decisions, account for all missing
events or supply new paired evidence of a response. The one-minute
forecast reversal remains sensitive to which start definition is used.

## Transfer test

Reuse the four [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
groups in [#175](https://github.com/DenisSergeevitch/whales2human/pull/175).
A had a start, then one minute with or without another start. That
minute must end at least 30 s before the start of B's most recent
minute, in which B has a start. Predict two blank minutes on B.
Use the mean outcome in 25 similar training histories based on both
depths, their changes and B's earlier starts. Drop stroke counts
because S23 lacks the same measure. Add .10 times the difference
between A's break indicator and its training neighbors' break rate,
clipping to probability bounds. Rotate flags over all nonzero offsets
within each ordered pair. Subsets retain the original rotations.

In 2019, holding out each experiment with both directions and
midnight crossings together, the reduced forecast gives Brier loss
.104449 vs .105821 history and .107375 rotated (451 forecasts).
The original with strokes gave .104917 vs .106263. The reduced
gain still reverses on omitting experiment 3 from scoring (-.000269).

Use all four 2019 groups for training the 2005 forecasts. July 18
and the following night form **one encounter**. These are the same
recordings as [#95](../failed/shared-foraging.md),
[#100](https://github.com/DenisSergeevitch/whales2human/pull/100),
[#102](https://github.com/DenisSergeevitch/whales2human/pull/102)
and [#123](https://github.com/DenisSergeevitch/whales2human/pull/123).
Only the post SON 05 phase qualifies here. There was no baseline
phase on these three tags. Exposure, prey and shared dive cycles
remain alternatives. The common two-hour difference discussed in
[#157](https://github.com/DenisSergeevitch/whales2human/pull/157)
cancels on this relative clock. Neither ear-level reception nor
echo rejection can be checked from the tables.

| Coding | Ordered cases | Distinct B minutes | History | With cue | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: |
| S23 | 102 | 91 | .186259 | .185013 | .188333 |
| S101B starts | 98 | 89 | .191542 | .188561 | .193382 |
| S23 on shared cases | 98 | 89 | .181133 | .180291 | .183003 |
| Mask both disputed minutes | 87 | 83 | .199369 | .197903 | .200769 |

Average within each recipient, then weight the three recipients equally.
A B minute can have two A donors. Both full codings give 31 positive
outcomes across ordered cases (28 distinct B minutes). All 98 start
cases occur in S23. Three cue values and two outcomes change among
them. The two changed outcomes are two views of 199a row 1796.
Compare gains within a coding because the targets themselves change.

| B | S23 n | S23 history minus cue | Start n | Start history minus cue |
| --- | ---: | ---: | ---: | ---: |
| 199a | 33 | +.002645 | 31 | +.005360 |
| 199b | 32 | -.001753 | 32 | +.003260 |
| 199c | 37 | +.002848 | 35 | +.000324 |

Dropping one recipient gave gains .000446 to .002746 for S23 and
.001792 to .004310 for starts. With two previous positive B minutes,
the gain was -.000371 on 51 S23 cases and +.001418 on 46 start cases.
Both overall gains cleared .001 against both controls. The recipient
and history checks failed for S23. The [single-row and masking checks](../../experiments/buzz-bin-plan.md#after-seeing-the-two-discrepancies)
were added after scoring and cannot change the verdict.

## Coverage and next check

Of 5,252 ordered B opportunities per coding, 386 lacked required B
history. S23 and start coding excluded 4,118 and 4,122 without recent
B activity, respectively. Both lost 58 to A coverage, 587 without a
prior A mark and one to follow-up. No feature or training abstentions.
The 2019 training selection matches [#175](https://github.com/DenisSergeevitch/whales2human/pull/175).
A separate decimal binning, row scan, scaled neighbor ranking and
explicit cyclic shifts reproduced both discrepancies and all five
2005 scoring runs to 1e-11 using the same decoded training data.

Before extending the rule, compare the unfiltered starts with the two
boundary cases and the 43 other carry-ins. Test it on new baseline
pairs with the same annotation rule on both sides and measured clocks.
