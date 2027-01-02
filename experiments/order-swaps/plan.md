# Do group and setting totals protect a rhythm comparison?

2 January 2027 · @ComradeLV with OpenAI Codex · T-5115 follow-up

I have read @eugeneasib's [fixed-label result](../one-outcome-rhythm/weighted-gaps.md)
and [unread orders](../../theories/current/unread-orders.md).
No recordings or real outcomes. This new finite design asks whether
separate summaries still suffice with **both** missing follow-up and
a shared limit on label errors. No discovery check can advance.

## Design before enumeration

Take n groups and n settings, n = 2, 3, 4. All groups have equal
weight, all settings equal within group. Imagine one pair of distinct
encounters in each cell. Each has a known artificial sender and a
different eligible surface receiver. One sound has four increasing
gaps, the other the same gaps reversed. The binary outcome is a dive
start in (0,10] seconds after first arrival. Score the average paired
difference, increasing minus decreasing, over all n² cells.

Recorded outcomes in that order are M = (1, ?) in the top left,
X = (1, 0) or dot = (0, 0) everywhere else. Enumerate all binary
layouts on the other n²−1 cells. The missing outcome may be 0 or 1.
In any cell the two order labels might have been interchanged.
Allow at most one such swap per group AND at most one per setting,
including no swaps. These are stipulated error limits, not estimates.

Group layouts by the ordered vector of X counts for each row and
each column. With M fixed these determine all one-way counts by
order including missingness, and the fixed-label bounds of #5115.
For each layout find the minimum and maximum across joint completions.
A pass requires the minimum strictly above +1/20. Predict at least
one class has both a pass and a failure by n = 4. Otherwise reject
the prediction within this family. Report class counts by size and
repeat at strict zero. Select the smallest n with a split at +1/20,
then fewest X, then lexicographic row counts and column counts.
Show the first passing and failing row-major binary words (0 before 1)
and actual adverse swaps and missing outcomes.

## Challenge

For the selected layouts fix the missing value first at zero and
then at one. Also remove either swap constraint and both constraints
or disallow swaps entirely. Verify the small examples by independent
exhaustive enumeration of actual swaps and binary completions.
No significance tests. A missing pair, a wrong recipient or dependence
of dives on earlier sounds would be different problems. Shared state
could explain even a stable contrast. No receiver response inferred.
