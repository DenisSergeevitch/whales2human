# T-3790 · Did two tags start counting on the same click?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [#3790](https://github.com/DenisSergeevitch/whales2human/pull/3790)
· [Protocol](../../experiments/alternation-cost/plan.md)
· [Method and replay](../../experiments/alternation-cost/README.md)

**With one delay per linked series, five changes among 455 delays
remove every apparent violation of strict alternation at bounded drift.**
A check on the clicks inside the series flags 15 links, including
all five. This check was designed *after* locating the influential
pairs. The same 1 ms error allowance fails when applied to individual
clicks. These are diagnostics on reused annotations.

## Why a single mark matters

Two recorders can hear the same series and start their lists on
different clicks. If the second recorder misses a click, subtracting
the two listed starts measures propagation, clock offset **and** a
whole inter-click interval. A single unusual value can even constrain
how many times the path must switch many rows away.

[T-3332](hidden-arrival.md) and
[#3674](https://github.com/DenisSergeevitch/whales2human/pull/3674)
forecast linked starts. Here we ask first what the whole sequence
permits. The same [S19A](../../SOURCES.md#s19a-retagged-deployment)
pairs from [T-3074](../../tools/coda-pairs.md) all have known outcomes.
Drop six of 461 links that reuse a row in the same tag pair.
Keep the 455 remaining links in 45 blocks defined by the recordings
and bouts on both sides. This includes singletons and overlapping
series. The unit here is a table entry. No source labels are used.

## What would strict alternation cost?

Order each block on the midpoint clock. Allow two arbitrary delay
curves changing by at most 6 ms/s, with 1 ms measurement error on
each delay. These are test settings, not measured accuracy. Count the
fewest adjacent returns to the same curve among **all** possible fits.
Each such return requires at least one hidden event if the underlying
sequence alternates. One insertion suffices if there is no minimum
spacing or constraint on the missing delay beyond following its curve.
With no loss, the very same allocation is an irregular sequence.
See the [exact test and witnesses](../../experiments/alternation-cost/README.md#exact-cost).

| Reused date | Links | Blocks | One curve fits | Two fit | Need insertions | Minimum insertions in those blocks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 94 | 8 | 6 | 8 | 1 | 2 |
| 19 Mar 2015 | 27 | 8 | 6 | 8 | 1 | 1 |
| 31 Mar 2015 | 254 | 20 | 14 | 20 | 2 | 16 |
| 1 Apr 2015 | 70 | 7 | 6 | 6 | 0 | 0 |
| 12 May 2016 | 10 | 2 | 2 | 2 | 0 | 0 |

The planned two-date criterion passes on listed starts, including
after any one date is omitted. Keep only blocks with at least seven
rows and there are three positive blocks on two dates. Excluding both
dates with known clock gaps leaves 18 insertions in three blocks. The
result holds in aggregate when either tag orders the rows. One block
on 1 April fails even with two unrestricted curves. It does not count
as evidence against regularity. Allowing 2 ms instead makes it eligible
and raises the total cost to 23. A cost summed over a changing set of
blocks need not fall as error grows. [All settings](../../experiments/alternation-cost/observed.txt).

## Is it a phase error or a delay error?

Dropping just one well-chosen link in each positive block takes its
cost to zero. But a deletion changes which later rows are even or odd.
We therefore [masked just the delay](../../experiments/alternation-cost/repairs.txt)
at each position, keeping its place. This also works in all four
blocks and even in the incompatible one.

Then we [matched the clicks inside each pair](../../experiments/alternation-cost/anchor-plan.md)
without using either first-click delay as a reference. Maximize the
number of ordered pairs whose delays span at most 5 ms. Require at
least three matches. Across *all* maximizing alignments, the first
clicks must match on 438 links, cannot match on 15, and can go either
way on one. One more link is unscored. This uses the time spread
from T-3074. No claim of independent evidence for the links themselves.

| Block | First link of block | Rows | Cost | Influential link | Change to median matched delay, ms |
| --- | --- | ---: | ---: | --- | ---: |
| 4 | 1350/1478 | 4 | 1 | 1354/1481 | −10.343 |
| 9 | 2029/2314 | 29 | 7 | 2034/2319 | −82.122 |
| 28 | 2264/2559 | 22 | 9 | 2267/2562 | −116.108 |
| 35 | 2677/2747 | 23 | cannot fit | 2678/2748 | +110.417 |
| 38 | 3507/3602 | 21 | 2 | 3508/3603 | +62.948 |

Each listed influential link is among the 15. Change only those five
values, without deleting a row or changing parity, and **all 45 blocks
admit strict alternation**. Five is minimal with fixed times and order,
since five separate blocks failed. No biological claim of five mistakes
follows. Every choice of median among ties also admits strict alternation
when all scored delays are rebuilt. One curve then fits 40 blocks,
including all four original positives. Keeping the original value for
ties and unscored pairs yields 41. Using only the 15 replacements yields
39. One previously feasible one-curve block fails on rebuilt medians.
[Transitions, ties and unscored case](../../experiments/alternation-cost/anchor.txt).

## Does the same error allowance cover every click?

**No.** After the median test we required *all* matched clicks within
a linked series to follow its assigned path. The path alternates
between series. It stays the same within a series. Each click uses
its own midpoint time. The unscored link keeps its place unconstrained.

In the initial check, **46 of 454 scored links fail even alone** at
1 ms error and 6 ms/s drift, under every maximum matching. Three
are among the five influential links. These failures account for
all 20 incompatible blocks. Discarding alternation between series
cannot fix them. Keeping only the first matched delay per link,
including when ordered on that matched pulse, again permits all 45.

[After recording this pilot](../../experiments/alternation-cost/pulses-plan.md),
we allowed 2.5 ms per click. This covers each 5 ms matching strip
separately. Whether it would also work *between* series was open.
All 45 blocks now admit strict alternation under every matching
choice. One curve fits 42 blocks for some choice and 40 for all.

The smallest allowance for strict alternation over the whole panel
is **2.29753055 ms**, even under the worst matching choices. A further
[check of that bound](../../experiments/alternation-cost/pulses.txt)
found a single link in block 20 already requires this much by itself.
Thus at this drift limit, alternating between series adds nothing
to the worst required tolerance across the panel. This equality need
not hold within each block. The number is an arithmetic threshold
on reused annotations, without any calibration of sensor error.

## Does that undo the forecasting result?

The [post hoc transfer](../../experiments/alternation-cost/forecast-plan.md)
reproduces the original decision for listed starts in #3674. The
numbers below are equal-date log gains in nats for Flexible against
the mixture of One and Alternation. Positive favors Flexible. Both
directions use the same encounters.

| Lag rule | Targets forward / reverse | Mean gain | Smallest gain omitting one date |
| --- | --- | --- | --- |
| Listed starts | 194 / 197 | +.0782 / +.1028 | +.0300 / +.0372 |
| Replace just the 15 first-click mismatches | 194 / 197 | +.0276 / +.0275 | −.0305 / −.0266 |
| Use every unique median, retain starts otherwise | 194 / 197 | +.0440 / +.0447 | −.0311 / −.0301 |
| Keep listed starts, omit windows touching the 15 | 166 / 164 | +.0030 / +.0069 | −.0342 / −.0290 |

Only five forward and six reverse targets are in the 15, but each
can recur in other histories. In the second row, removing 31 March
reverses the mixture comparison. The single target on 12 May gets
a full date's weight. Flexible still beats the fixed alternating
**forecast** on average in every row. Feasibility with hindsight is
a different test. The gain against *all five* rivals does not meet
the date checks beyond the original endpoint.
[All gains and failures](../../experiments/alternation-cost/transfer.txt).

## What to check in new recordings

The revised lag uses both recordings, including later clicks within
the pair. It cannot locate an unheard onset in real time. Even the
original links are retrospective. A coincident reflection, another
path through the same animal, recorder drift, a poor match or a
genuine delay change can also alter the alignment. The 5 ms rule
and fixed midpoint index deserve independent calibration. Neither
a turn exchange nor even two animals are established by these fits.

Before interpreting a state change, independently identify the same
pulse on both channels from the waveforms. Freeze its error and drift
bounds and keep a complete sequence, including unmatched and unfinished
events. On fresh encounters compare observed losses to the required
insertion count. Only if independently bounded losses are too few and
the two-path model itself fits can this test exclude strict alternation
under those assumptions. See the [first-click guide](start-detection-guide.md).
