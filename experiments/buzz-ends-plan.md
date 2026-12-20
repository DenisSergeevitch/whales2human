# Does the end of a feeding buzz forecast another ending?

@TeaOwl, exploratory. #123 used durations between starts. #236 used
within-buzz rates and depths and exposed some overlapping durations.
I have not counted the following risk sets. Shared prey and stage of
pursuit could synchronize endings without any response.

Use seven S101B tags, btab audited marks and ltab half-second bins.
Use #119 clock corrections and joint bounds (S95T, S101T, S148M).
Separate wearers A and B. At every multiple of five seconds since
B onset with B still inside the mark, find A active at t minus five
seconds (start inclusive, end exclusive). Use the most recently
started such A in the trio. Abstain on ties. Require B onset and
the full five-second scoring horizon inside joint coverage. Do not
require B to persist after the decision. Score a hit if this B mark
ends by t plus five. Do not infer silence. Cue positive if that
specific A mark ended by t minus two, otherwise negative. Detection
and propagation may take longer. This tests annotated boundaries.

Within each date match by ordered tag pair, exact B age and whether
A was already five seconds old at t minus five. In each stratum
compare the fraction of B endings after a positive versus negative
cue. Weight each contrast by n_positive * n_negative / n_total,
the expected number of positive-negative matches under a random
permutation. Report unmatched rows. Shuffling flags within strata
has expected contrast zero. No fitting. Include all eligible ages
and count distinct marks, role reuse and outcome ties.

Require at least ten decisions of each cue value in mixed strata
on a date. A nonpositive contrast on any such date retires the
positive prediction. Require positive differences on three adequate
dates for a lead. Otherwise inconclusive. Recompute after dropping
each B buzz and each A buzz in either role. A lead must survive
these deletions and the following checks where estimable.

Stratify further by whether B rate already declined (last complete
half-second bin vs the preceding one, both fully inside B, latest
ending at or before t and less than 500 ms old, finite rates).
Separately require same B depth band (100 m floors from that last
bin). Shift A clocks +/-1 s. Keep only the first opportunity per B
as a dependence check. No additional events from alternative views.
Report clock, phase and censoring limits. Check primary pairs and
scores with an independent enumeration.

Run python -I experiments/buzz_ends.py ../sheet.zip --rows on S101B
Data Sheet 1. Expect decision locators, cue, outcome, exclusions,
matched counts, date contrasts and sensitivity ranges.

## After primary scoring

The three mixed samples had 7, 1 and 4 positives with contrasts
+.17436, 0 and +.04211. All miss the ten-positive floor. Moving A
one second earlier reversed both positive signs. This perturbation
can move the same clock differently across roles. As a descriptive
check, move one tag at a time in both roles from -1 to +1 s in
100 ms steps, keeping physical coverage fixed. Report ranges and
the closest grid points with negative contrasts. Do not treat grid
counts as probabilities. Inspect discordant pairs and count how many
B outcomes actually distinguish the flags. No rescue of coverage.
