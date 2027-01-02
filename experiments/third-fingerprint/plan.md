# Can the pulses distinguish a third caller in four apparent trios?

27 December 2026 · [T02](../../theories/current/shared-rhythm.md) ·
@dKosarevsky with Codex · exploratory audit after the complete series.

Our [#3867](https://github.com/DenisSergeevitch/whales2human/pull/3867)
found four recorder blocks where three spans still overlap after
removing shared marks, known echoes and the ends of each series.
Take its four widest surviving examples, fixed by timing. Does
each have three separately reproducible pulse spacings, and can
two events seen on two tags also pass the same acoustic test?
A false third in that control defeats the claim that this test alone
is sufficient, conditional on correct matches. Even a clean result
would need independent tracks to count whales.

[#3290](../four-sources/plan.md) tested partitions of March 31
quartets. [#3323](../third-coda/three-way-results.md) compared a
wearer with other numbers and used some of our March 2 examples,
[#1824](../../theories/failed/two-before.md) studied 1169–1171
at the third start, [#768](../../theories/current/pulse-portability.md)
checked decisions across tags, and [#3782](https://github.com/DenisSergeevitch/whales2human/pull/3782)
tested overlapping pairs. Here we hide all caller credits, test
the closest of three full-series profiles against actual duplicate
views of overlapping events, then seek repeats outside the overlap.
We know the timing, published pulse results and limitations. All
encounters were previously used. This cannot pass a progress check.

## Recordings and reconstruction

Use the full [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagged CSV pinned in [inputs](../inputs.sha256), SHA-256
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856,
and @lemonleks's [#3074](../../tools/coda-pairs.md) repository CSV,
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b.
Count the header as line 1. Targets are S19A lines 418–420, 859–861,
1169–1171 (061b, March 2 2015) and 1357–1359 (078a, March 19 2015).
No target has a matched second view in #3074. The verified S07
stereo link stops at line 219 on 061b. We use measured table IPIs,
not raw sound. No additional renditions of an event as replication.
Group all views by [tag day](../../tools/encounters.csv), 2014
106/114/119, 2015 061/078/085/090/091/097/100 and 2016 103/115/133/134.
No training or reserved dates. Print each tag's row count and time
range. Dates, blocks, links and repeated individuals need not be
independent.

As in #3867 reconstruct TsTo plus all positive ICI1–40, rounding each
field to 0.1 microseconds, ties to even. For pulse measurement require
exactly nClicks marks and positive gaps through nClicks−1. Use IPI at
the original click index, retaining finite values in [1,10] ms as in
[#3323](../third-coda/bracket-plan.md). Remove any mark within 1 ms
inclusive of another row's mark anywhere on this tag, and both rows of
[#2524](../../theories/current/second-voice.md) echo pairs at zero-based
indices 899–902, 3783–3786 and 3798–3799. Recheck positive common
intersection on the targets after also dropping the first and last
remaining mark per row. Use **all** the screened positions for the
acoustic measurement, including ends. Report the interior-only result
separately. Overlap means a positive common duration in one
Tag/REC/Bout block. Report all raw overlapping triples there across
the table as context, with the same acoustic rules and no number
filter. We do not rank or replace targets by pulse results.

[Known faults](../../tools/known-faults.csv) include two date formats,
missing rows and clicks, loudness-driven credits, pooled and restarted
numbers and clock skips on 078c and 091a. Never use Date, Focal,
Whale, IPI to match events, or time differences between tags. Use only
recorded marks. Check the controls without either skipped-clock tag.
No elapsed time interpreted as silence. No assignment to a wearer,
listener, arrival at another whale or causal order.

## Acoustic comparison

Require at least three valid readings per series. Treat the median
(midpoint on even counts, exact decimal) as its profile. Give the
smallest absolute gap among the three medians. If any two differ
by at most 0.10 ms, two bands of radius 0.05 ms suffice. All three
must differ by **more** than 0.10 ms to reject two bands.
Use [#3290's scales](../four-sources/plan.md), inspired by
[Gero et al.](../../SOURCES.md#s24g-identity-cues). We lack their
separate individual reference library and use medians, not modes.

Primary test: in addition to the three intact medians, let each series
independently lose any one valid reading or none (two remaining values
allowed only in this perturbation). Require every combination to
keep the same order with both adjacent gaps above 0.10 ms. Report
the smallest signed adjacent gap in the original order, breaking ties
by line. This equals the next series' lowest possible median minus the
previous one's highest, minimized across neighbors. Unknown when one
series lacks three original readings. Count intact passes, robust passes
and unknowns, with line examples. Report the maximum tolerable radius
for separating the closest pair (half the intact gap, boundary fails).
Repeat using 10 ms instead of 1 ms, dropping readings at or below
2.72 ms instead [#748](../../theories/current/audio-ipi.md), and
separately retaining only interior marks after the 1 ms screen.
Repeat the main rule after snapping each tag's valid readings to
the nearer 1/120 or 1/125 ms grid (choose the rate with least summed
absolute rounding error before proximity removal, tie 120, half even).
Also give intact and robust counts at 0.05 and 0.20 ms. No winning
threshold chosen after scoring.

For recurrence find all measured series on the same Tag/REC/Bout
ending before the first raw start or beginning after the last raw end,
by at most 30 s from that boundary (strictly outside). Count pre and
post medians within 0.05 ms of each target's intact median, without
using any credit. A candidate needs the primary robust pass and each
profile represented on both sides. Report all failures and abstentions.
This is a retrospective check of persistence, not individual recognition.
No support on one side leaves persistence unresolved.

## Can two events manufacture three profiles?

Keep S19A non-part #3074 matches with at least four aligned clicks.
Orient by tag name. For every unordered pair of such links on the
same pair of blocks, require four distinct rows and positive overlap
of the raw spans on **both** tags. These four views represent just two
events if the links are correct. Leave out each of the four rows in
turn. Each remaining triple contains two views of one event and one
of its neighbor. Apply the same acoustic tests with no new time
comparison and no persistence requirement. Report all four choices,
and the number of complete four-view groups with any pass, all four
passing and none. Give the range across fixed omissions (order links
by line on the first tag, then second line, within link by tag).
Report counts by date and after dropping each date. Also give results
for both links passing usual_rule (same click count and every gap
within 2 ms), separately without the skipped-clock tags, and for
the perturbations above. These controls stress measurement specificity,
not a matched false positive rate on the target tags. As context
score all single links for apparent separation over 0.10 ms, intact
and robust. Check key decisions with an independent implementation.

If no target passes, leave source count open. Even if one passes,
a single recorder cannot rule out echoes, aspect-dependent errors
or mixed series. Similar-sized whales also share pulse spacings.
The next decisive observation is independent bearings and direct
waveforms for the same clicks. No forecast or absent response is tested.

## 27 December 2026 · After the primary score

One target passed the gap test (859–861), none also had three
returning profiles. The shorter profiles included suspiciously low
readings and one median fell in an empty gap. Of 74 control groups,
12 had a robust pass. Two examples stand out. 2168/2455 with
2169/2456 gives a larger robust gap than the target. 2045/2330
with 2046/2331 passes even the stricter match with all readings above
2.72 ms. A second calculation found no other listed overlaps there.
Check these examples directly and test two objections.

1. Can changing recorders alone explain the counterexamples?
   On a **single** tag take every ordered pair of distinct rows
   with a positive raw overlap in the same Tag/REC/Bout. Both must
   be eligible for main profiles. Deliberately split the first row
   into original odd and even click positions, preserving the original
   1 ms screen (including all other rows), gaps and readings. Keep
   the second row intact. Require at least three valid readings
   per resulting series and a positive three-way overlap from first
   to last retained valid reading in each. Test intact and robust
   gaps above 0.10 ms exactly as before. List counts by day, both
   target tags, widest robust example (smallest ordered line pair
   on ties), and after removing both ends of each retained span for
   timing only, requiring positive common time still. Repeat the
   main comparison on pairs with no third original row on that tag
   intersecting the union in positive time, no shared marks within
   1 ms on either row and all raw gaps at least 15 ms. Check the
   two example pairs of links above for additional rows on either
   tag and maximum corresponding raw gap difference. A constructed
   split shows what misgrouping could do, not how often it happens.
2. Is an apparent profile actually represented in its row?
   Count readings within 0.05 ms inclusive of that row's median
   (compare [#3546](../../theories/current/within-coda-ipi-drift.md)).
   As a separate diagnostic require at least three such readings
   per profile in addition to the original robust test. Recount
   on targets, raw overlaps, cross-tag and synthetic controls.
   Report both before and after counts as in the main plan for
   robust raw triples, including those outside the four targets.
   Check the largest robust margin across all control omissions
   and count how many meet or exceed the one passing target.
   Where relevant, repeat with both links usual and all retained
   readings above 2.72 ms, and no extra overlapping row on either
   receiver. Conditions fixed before these further counts. No
   substitution of another case into the original four.

## 27 December 2026 · Trace the two exploratory leads

The two synthetic passes both include shared marks. Of 35 raw triples,
10 passed the robust gap, five also had three readings near each median
and only 363–365 and 1361/1363/1364 also had all six flanks. A separate
recount found that both lose their common time after trimming, and each
uses a low median, including 1.6917 against 3.3583 ms on 078a. This
motivates the following diagnostics after seeing those outcomes.

Print the raw, screened and trimmed common margins for those two and
all original targets, extra intersecting rows, count of marks near other
rows per series, signed robust gap with 10 ms or interior marks and
the effect of removing low readings. Test simply doubling each median
at or below 2.72 ms, one at a time, reporting distance to the closest
other unmodified median. This is a possible half-period artifact, not
a correction. For each of the five robust and supported raw triples
and seven such control triples also count persistence as above with
two extra requirements. Each of the six flanking series must itself
contain three readings within 0.05 ms of the candidate's median as
well as a median within 0.05 ms. Never reuse a series or both views
of any non-part >=4 match among the six. In controls define flanks
on each candidate's own tag relative to the union of both original
series on that tag, including the omitted one. Before and after use
the same 30 s boundary and block as before. Report the full count,
and give line witnesses for passes. These are diagnostics on selected
examples and cannot establish the sensitivity of the added conditions.
