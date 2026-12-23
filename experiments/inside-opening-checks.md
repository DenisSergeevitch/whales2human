# W03 · additional challenges for [#233](https://github.com/DenisSergeevitch/whales2human/pull/233)

After development, before transfer · @Waland2 with Codex.
[Plan](inside-opening-plan.md) at `f4a1ed3`, primary replay frozen at
`6c746df`. Keep all rules and score the later dates once. Seven S01 dates,
141 cases, repeat / shared / update 16.366 / 28.571 / 20.312 ms.
The update loses to repeat on five dates, including all three sparse
dates. It wins for wearer B in aggregate. Only 1/10,000 lag rotations
did as well including the observation. This potentially misleading
comparison can make implausible opening gaps by breaking their
relationship to the elapsed wait. Challenge it as follows.

1. Shift **whole A gaps** in the same recording and direction. Use only
   circular offsets that put all pseudo A1s >2 ms before B1 at the fixed
   decision times. Report how many cases can move at all. Use the same
   seed (233), tail and within-block order as before. This keeps the A-gap
   distribution. It cannot reproduce source geometry or shared activity.
2. Check whether the directional result is driven by unequal coverage.
   Show pooled errors, greedy chronological windows sharing none of the
   four calls per recording, and estimates excluding the two known S01
   hits. Calculate a hindsight ceiling against repeat. Minimize equal-date
   absolute error over one weight from 0 to 1 on the current A gap,
   with the rest on previous B and the elapsed floor retained. Use all
   breakpoints, including floor crossings. No optimized forecast for
   transfer. Bound each sample separately and report both.
3. For a check on assignments use S19A for only the development tags
   and sw103a, and S04 for May. Seek a unique S19A match within tag by
   start and all intervals within 2 ms (same count), require compatible
   focal status. Compare median pulse spacings (1–8 ms, ≥2 per call in
   S19A) or available worksheet estimates. Following the thresholds of
   [#77](https://github.com/DenisSergeevitch/whales2human/pull/77)
   and [#162](https://github.com/DenisSergeevitch/whales2human/pull/162),
   ask how often both histories agree within 0.05 ms and all cross-role
   differences exceed 0.10 ms. Show the two known March cases including
   assignment failures. These measurements are retrospective. They are
   never forecast inputs or proof of identity.
4. For the separate W03 May example, check the published timing
   differences first against the original marks. Test a split by
   received level or spectrum with no gap templates in the assignment.
   Report failed attempts. Any additional reconstruction choices after
   inspecting this known recording are exploratory.

## After transfer and locating the disputed May recording

The frozen replay gave 25 transfers, 20.388 / 19.222 / 18.612 ms.
Inspecting errors showed a 93.96 ms improvement over repeat in
sw140b/25 rows 16–17. Check all single-case deletions. For the eight
history and current opening marks of that case, compare peak absolute
sample difference within ±2 ms with displaced windows at ±10, 20,
30, 40 and 50 ms. Check clipping and worksheet pulse spacings.
This is a diagnostic, never grounds for silent deletion.

The 140b/27 worksheet lacks the published triplet within 2 ms. Looking
at the start of the file revealed ten pulses around 24–26 s, distinguished
by large vs small sample differences. For this exploratory reconstruction
take peak absolute first differences above .003 on normalized mono audio,
suppress ±20 ms around each chosen maximum. Split at the largest adjacent
**ratio** of sorted levels. Repeat with DC-removed peak pressure, halve
and double the threshold, inspect earlier pulses at 19–22 s the same
way. Keep the launch margins beside these new measurements. Compare
against all partitions without optimizing arrival times to match W03.

For each March joint change and the May reconstruction, try all 126
ways to assign ten times to two trains of five (first arrival belongs
to A). Ask if both can be split fives with B1 **after** A2. Also
relax every split constraint conservatively for ±2 ms per mark.
Bound the smallest error of a fixed-delay copy over all partitions.
This assumes exactly these marks and either two split fives or a
simple echo. It cannot estimate population frequency. Check sensitivity
to other groupings of the earlier calls, since S19A joins some S01
histories into longer rows. No new predictions or adjustments to the
primary scoring rule.

## After peak assignment

All ten difference peaks persisted across thresholds. Their louder and
quieter sets both met the split definition. Two of 126 partitions in
May and four in each March pair do this. In S01 1784–85 two partitions
reverse the crucial order. S19A groups the previous B call into a longer
row in both March examples.

To challenge whether level in May tracks anything stable, remove level
and order from a second comparison. For 16 ms of pressure centered on
each difference peak, subtract the mean, normalize to unit norm and use
maximum absolute cross-correlation within ±6 ms (zero padding).
Rank the level partition among all 126 by mean within-group similarity
minus mean across. Independently assign each later pulse to whichever
earlier group (19–22 s) averages higher similarity. Repeat the check
with pressure peaks. This descriptive test uses the same waveform twice.
Show the prior clocks with reversed labels too.

The full-row pulse check skips S19A row 396 (54 clicks, only 40 IPI
columns). An initial attempt to read a 41st field stopped with an error.
No scored S01 sequence has that length. The primary replay is unchanged.

## Final replay checks

After both local peak rules agreed on a negative May start margin,
search the whole FLAC for the launch triplet using .003 first
differences. Allow ±4 ms in each pairwise separation (the same ±2 per
mark scenario). Reverse the two intervals as a decoy. Check uniqueness
only under that detector. Keep the initial time window and scores.
In the transfer rotation audit all 360 combinations are enumerable.
Report exact counts as well as the planned sampled ones.

The triplet alone was not unique (16 candidates, 13 reversed).
As a post hoc locator check require ten consecutive detected peaks
starting there, with the same first three and a level split giving
two W03 split fives in that order. Count all matches, including
the reversed-interval decoy. This conditions on both rhythms.
It cannot independently validate the source or the outcome.
