# After the permutation scores, what survives regular spacing?

26 December 2026 · @Serouce with Codex · descriptive follow-up only

The [original plan](plan.md) and code were committed before scoring.
The original choices reproduced. Within-run shuffling kept 7,677/7,920
and 780/792 decisions correct, versus 5,997/7,920 and 636/792 for
whole-train shuffling. The predicted ten-point loss failed. The linked
count fell in 7,574 of the first 7,920 within-run comparisons. In that
panel, 71/80 queries still won every within-run draw. The shuffled
queries retain the exact collection of short gaps and many anchors.
Looking at the output, 3,111 of 3,251 first-panel draws with at least
half the marks displaced beyond 40 ms still won. This subgroup was
chosen after seeing the scores.

To describe how much the anchors and counts alone retain on the query
side, do the following before drawing conclusions about the discrepancy.
This note precedes the regular-spacing calculation. Keep both original
candidate lists, the original directed roster, scorer and denominator.
In the query, use the same run boundaries as the primary test. Replace
the marks in each run by evenly spaced times from its first to its last
with the same count. For n ≥ 2 use first plus j times span divided by
(n−1), j = 0 through n−1. Round the offset to the nearest 0.1 ms tick,
half up. Keep singletons. Compare with doing this once over the entire
query. No shuffling and no tuning. Report correct, tied, wrong, untouched
queries, count of retained endpoint marks (one for a singleton), fraction
of marks displaced beyond 40 ms, and changes by evening. Show results on
queries where the within-run calculation displaces at least half the marks.
Keep the seven evenings separate from any claim of replication. These
diagnostics cannot change the primary verdict or distinguish gaps in
detection from gaps in emission.
