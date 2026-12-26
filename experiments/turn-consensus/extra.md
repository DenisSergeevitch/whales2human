# How many more label changes could rescue this forecast?

26 December 2026 · exploratory addition after seeing the
[primary](plan.md) field scores and the first simulation cells

At the minimum of 63 changes, even the most favorable equal-date
gain was about −10 percentage points. The pooled upper limit was
−19/116. There are only two windows across the two sparsest dates.
Before computing the following thresholds, we suspect a very small
additional budget could make the date-balanced gain positive while
the pooled gain stays negative.

Keep the primary links, blocks, window signs, denominators, score,
two rivals and costs unchanged. Now allow **any** number of
consensus symbols, including a label from neither record at any
position. Pay for both edits in that case. Keep every partial
pairing, even those that were nonoptimal before, with free renaming.
No penalty for unused or additional labels. Keep one joint history
per block. Do not retrain, change issue times or redo other gates.

1. How many edits in addition to 63 are needed for the smaller
   of the two gains to reach zero, become strictly positive or
   reach .05? Report each threshold for equal dates and pooled
   windows. Also repeat after dropping both single-window dates,
   starting from the new minimum cost and keeping other blocks
   fixed. Test the specific expectation that **at most four** extra
   edits suffice for a positive equal-date gain but fail for the
   pooled score. Give a witness of the changes by block.
2. Give the best smaller gain at every extra budget 0 through
   32 for these four choices. If any target remains out of reach,
   print >32 for it. This is a deliberate bound on the search,
   not an estimate of the actual number of errors. Preserve all
   existing results. These are optimistic retrospective choices.
   They cannot turn this into a validated forecast.
3. Verify consistency at zero extra budget, monotonicity and exact
   score reconstruction from attaining sequences. Test ≥100 tiny
   instances against an independent enumeration of arbitrary
   consensus partitions, seed 34452. Validate two-coordinate
   optimization against full enumeration on small grouped examples.
   If an exact search stops early, report the proven bounds only.

## A finite reduction

For one pairing of the observed label sets, keep the union of the
two renamed alphabets and three new symbols. Three suffice at any
length. Scan positions from left to right. When the original answer
uses an external symbol, copy its code if that symbol occurred in
the last two positions. Otherwise pick an external code different
from the external codes at those positions. This preserves every
equality in every length-three window, and all costs.

Within a fixed pairing track the last two symbols, both integer
gains and the smallest cost to reach them. A state at least as costly
and no better on either gain with the same last two symbols can
be dropped. Positions outside the union of scored windows may be
filled at their minimum cost. Combining levels with one shared
pairing preserves any coupling across disjoint runs in a block.
After optimizing pairings, combine block frontiers at equal cost
by vector sums, then apply the known date weights as positive
rationals. Pruning can use only bounds valid for **both** rivals.
