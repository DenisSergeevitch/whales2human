# Can allowing false rows beat the best flips?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Additional calculation for [#4238](https://github.com/DenisSergeevitch/whales2human/pull/4238).**
Use the [original plan](plan.md) unchanged for input, split,
timing, score and admissible repairs. In my own pure-omission
implementation the fixed thresholds were 211 and 120 and the
recomputed thresholds 195 and 115. The four-unit bound per bad
row protected 92 and 55 omissions at 28 and 16 bad rows. We knew
the previous 135 and 77 mixed failures on fixed blocks. I have
not yet measured the exact flip optima after rebuilding the
blocks. The comparisons use the same observations throughout.
No inference on actual corruption rates, populations or listeners.

## Computation

Use unlimited capacity and ordinary physical costs for joining
the blocks. For the full and reduced panels respectively, use all
row budgets from zero through 28 and 16. Test omission upper
budgets 0 through 135 and 77. Extend to 211 and 120 only if needed
to find a failure at the largest row budget. Within a group of
consecutive original blocks, expand each joined gap D by
ceil(D/10)−1 free binary labels in their mandatory positions.
A listed label may be flipped at cost one. A mandatory insertion
costs no flips. For every attainable count of ones, number of
flips and terminal role keep the least number of switches of the
expanded list. Optimize all further inserted labels and prove
where those extra insertions can go, including the case of a
constant expanded list.

Minimize the total corrected score jointly over groupings and
both budgets. Require exact signs or explicit rounding intervals.
Recover an attaining correction at first failure and check the
costs and corrected score. Recheck the local calculation by
enumerating all binary labels and insertion allocations on small
artificial words, including compulsory insertions, exact multiples
of ten, monochrome words and unequal endpoints.

## A bound for deletions

For an edit budget E and at most M omitted starts let F(e,M)
be the sharp minimum allowing up to e flips but no false rows.
Given d actual deletions, restore each deleted row at its original
time with its original label. Show the total score can increase
by at most two per restoration, even if blocks coalesce. A deleted
row with a replacement exactly at that time may instead be treated
as a retained or flipped row before counting d. Test the bound

    min over d = 0,...,E of F(E−d,M) − 2d.

At each largest row budget I predict this lower bound will remain
strictly positive one omission before the first feasible failure
by flips. If that holds it proves the same first failure for the
larger class including deletions. If either bound is nonpositive
or unresolved, report a bracket between guaranteed protection and
the attained failure with flips. Do not equate bracket endpoints.
Report the controlling deletion count and both scores at the
disputed budgets. Include a small enumeration with actual
deletions that can split blocks and check the inequality there.
Export aggregates only, with no edited sequences or identifiers.
