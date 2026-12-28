# How to disprove one rhythm without knowing which click is missing

[Protocol](plan.md) · [Observed examples](results.txt) · [Code](shape.py)

## A three-row counterexample

Suppose three calls have three marked clicks each. Their internal clicks
fall a quarter, a half and three quarters of the way through. Each pair
fits a four-click template by including both internal positions and
omitting one in each row. With tolerance below one eighth, the three
allowed intervals are disjoint. Even the longer template has only two
internal slots. Every pair passes and the three rows still need a cut.
The .005 spacing requirement is met by every pair.

This also occurs with **four** observed clicks. In S782M the contiguous
range 24 through 28 of 31 July 2004 passes all ten pair checks at .02.
After scoring, we looked for the first failing triple inside that range.
It is 24, 27, 28. None of its pairs fits four template clicks. With five
clicks the only possible omissions are as follows. Slots start at zero.

| Catalogue rows | Slot missing from first row | Slot missing from second row |
| --- | ---: | ---: |
| 24 and 27 | 3 | 2 |
| 24 and 28 | 3 | 2 |
| 27 and 28 | 2 | 3 |

Row 28 needs slot 2 missing against row 24 and slot 3 missing against
row 27. One row cannot make both choices. This
obstruction persists even if all pairs must use the same length.
[Reproduce](score.py) by enumerating the choices at the printed locators.

## Exact feasibility at fixed length

Try each common template length L satisfying n ≤ L ≤ n+1 for every
row count n. A complete row puts its observed mark i at slot i. In a
short row use binary offsets b from zero-based observed indices. Fix
the first offset to 0 and the last to 1. Require them nondecreasing.
Every assignment skips exactly one interior slot and every such skip
gives one assignment. The mark goes to slot i+b.

A mark at slot j requires the template coordinate q[j] to be within
its allowed interval [a,b]. Write d=.005. In the shifted coordinates
q[j]−jd we require only a nondecreasing sequence. Therefore every
selected lower bound a at j and every selected upper bound B at k ≥ j
must obey

    a + (k−j)d ≤ B.

This includes the two exact endpoints. Conversely choose each shifted
coordinate as the **largest shifted lower bound so far**. These choices
increase weakly. The inequalities ensure that they never exceed any
upper bound at that coordinate. The fixed left endpoint starts the
sequence even if some slots have no observations. This proves sufficiency.

Every violation forbids selecting two placements at once. If a placement
is fixed this is a unary ban, and two conflicting fixed placements
end the test. In the remaining cases add both implications of
`not A or not B`. Monotonicity also needs just two literals per clause.
This reduces the test to 2-SAT, with at most one variable per observed
internal mark. No enumeration of products of possible hole positions
is necessary.

The code takes transitive closure of the implications. A literal and
its complement implying each other force failure. Otherwise select an
unset literal that does not imply its complement, and select everything
it implies. This cannot force both signs of another variable, since
contraposition would give a path to the selected literal's complement.
It cannot conflict with an earlier selection either. That selection
would already have implied the opposite sign. Repeating assigns every
offset. The program checks every recovered template directly against
the observed marks.

## Endpoints and normalization

Losing the last click for a shorter row changes the denominator of
every retained position. Its span c on the full template equals the
last retained position, between (n−1)d and 1−d. Multiply its allowed
intervals by c and pin that last position to c. Every displayed
inequality is now linear in c. Intersecting the resulting half-lines
is exact. A first-click loss is the same problem in reverse. This
works for two unequal-length rows with the longer one complete.
It does **not** extend the published whole-run minimum to edge losses.

If *all* rows lose the same final click, any common complete template
with enough spare spacing can be scaled by 1−d and extended by one
mark at 1. It has identical observed normalized positions and can have
a different true length. For example, a complete [0,.5,1] and an
underlying [0,.4,.8,1] with the last click lost are indistinguishable
when tempo is free.

Even ordinary time errors on retained endpoints affect every mark.
For true positions q in [0,1] and errors e measured in units of the
true duration, the normalized observation is

    y = (q + e_i − e_first) / (1 + e_last − e_first).

If each absolute error is at most h < 1/2, the absolute difference
between y and q is at most 2h/(1−2h). The two endpoint errors are
shared across marks. Our tolerance describes feasible positions.
It is neither a sampling model nor evidence of independent jitter.

## Fewest cuts and the cost of omissions

Every rule used for segmentation survives restriction to a subsegment.
For the longest feasible prefix, take any optimal partition, remove
that prefix and keep what remains of the other segments. At least
its first segment disappeared. Thus the greedy first cut loses
nothing. Induction proves optimality, and reversing row order
preserves the number of cuts. This gives no unique location for them.
For example, middle marks .25, .50, .75 permit either of the two cuts.

[The second implementation](verify.py) inserts an explicit blank for
each possible missing slot, intersects the resulting intervals and
propagates earliest and latest coordinates directly. It merges equal
boxes and takes the least segment count over all possible previous
cuts. For a lost end it independently compares the shorter row against
the longer row's earliest and latest coordinates, checking minimum
spacings within the compressed shorter row as well.

[The budget calculation](budget-plan.md) needs more than greedy cuts.
The cost of a feasible segment at length L is the sum of L−n over its
rows. The shortest feasible template minimizes that cost. At each end,
try every feasible start and add one segment and its cost to every
remaining choice for the prefix. A choice with at least as many cuts
and at least as many omissions as another can be discarded at once,
because all suffixes are still available. Add the resulting possibilities
across blocks in the same way.

Isolating every damaged row by two cuts restores a complete-data fit
on every piece. Even a different kind of row error cannot save more
than two cuts per affected row if the roster and order are fixed.
This bound is attainable. A complete four-click row, its three-click
version missing one middle mark and a second copy of the complete row
need two cuts without omissions and none with one omission.
