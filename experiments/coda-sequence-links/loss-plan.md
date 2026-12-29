# How many missing rows could undo the order check?

26 December 2026 · exploratory follow-up after [the main scores](result.txt).
At 1 ms the 274 eligible references were the only optimal choice.
All three alternatives were excluded even under the two specified
losses. At 2 ms one missing copy sometimes sufficed. This supplement
asks a different question about the same lists. Can we bound **any**
pattern of missing rows at 1 ms, including adjacent losses?

Use exactly [the original graphs](plan.md), no new inputs or split.
A loss erases a whole row on either tag and all its incident edges.
No moving, merging or adding of timestamps. Do not erase either end of
the alternative under test. Use all three non-reference 1 ms edges
separately, irrespective of query direction. No natural loss model.

For each alternative e let K be the original maximum number of ordered
links on its date, and L the maximum with e required. Find L by taking
one plus the best chains strictly before and strictly after e on both
tags. Dropping one row destroys at most one link of the original optimum
and cannot increase L. Thus fewer than K−L row losses cannot allow e
in any optimum. Exactly K−L cannot **force** it, because a chain avoiding
e still has at least L edges. Compare both bounds with actual losses.

Construct witnesses from the original optimum. Mark its links that
cannot coexist with e, including shared endpoints. For each marked
link erase one endpoint other than either of e's, preferring A, then
repeat preferring B. Also try retaining one marked link at a time and
erasing one end of every other marked link. Count the smallest witness
for possible and forced separately. Verify each reported witness with
a second dynamic program on both lists. If bounds differ, give a range
and leave the minimum open. Do not call the lower bound sharp without
a construction. Report how many incompatible links lie strictly between
the two ends in rank, apart from the incident links. Summarize all three
alternatives and the worst case. No claim about other deletions at 2 ms,
other data, or biological repeatability.

Run `python -I experiments/coda-sequence-links/loss.py S01.csv`.
