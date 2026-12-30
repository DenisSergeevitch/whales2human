# Which totals can make recovery rates agree?

[Results](README.md) · [First plan](plan.md) · [Reproducible examples](results.txt)

Fix the pulse memberships first. Assume each mark is real, one
per list per pulse. Let a be the size of the first list, b that of
the check list and h their overlap. Let U be the union of **all**
lists. A possible common integer population N must be at least U
and larger than every list size. Every such N gives an abstract
table by adding N−U empty memberships. This construction puts no
physical bound on the number of unseen events in a time interval.

The signed difference between recovery on the first list and
outside it is

    d(N) = h/a − (b−h)/(N−a) = (hN−ab)/(a(N−a)).

A direction with h>0 admits equality only at N=ab/h. All nonempty
lists with positive pair overlaps can achieve equality in all
directions exactly when those ratios coincide at a permissible
integer. A zero overlap prevents exact equality for that pair.

## A sharp tolerance check

At tolerance r≥0 take p=h/a and m=b−h. The acceptable totals satisfy

    p−r ≤ m/(N−a) ≤ p+r.

* For m=0 the discrepancy is constant p. Keep every total if p≤r.
* For m>0 an upper bound p+r=0 is impossible. Otherwise require
  N≥a+ceil(m/(p+r)). If p>r, also require N≤a+floor(m/(p−r)).
* Intersect these bands across directions and the population limits.
  An empty intersection rules out simultaneous agreement within r.
  Any integer left gives a witness by the empty-membership construction.
  For the strict check use open endpoints, excluding integer equalities.

[recover.py](recover.py) finds the infimum without setting an upper
cutoff. Each d is nondecreasing. The objective is the larger of
max d and −min d. The first rises weakly and the second falls weakly.
When at least one overlap is positive, max d eventually stays
positive and −min d tends to a nonpositive limit. Double N to bracket
their crossing, bisect, then compare the two adjacent integers, or
use the lower bound if it already lies on the rising side. Intersect
the lower bounds at the best tolerance to recover the earliest tie.
If all overlaps are zero the infimum is zero, approached only as
N grows without bound. The output uses `None` for the unattained N.

[trade.py](trade.py) certifies each optimum it scores with the
closed and strict bands. [independent.py](independent.py) expands
table counts into sets and increments N one by one until a positive
signed difference attains the largest absolute difference. From
that point no larger N can do better. The zero-overlap case is
handled separately. All three methods agree for 2,114 tables with
each visible count between zero and two and every list nonempty.
The programs use exact rational or integer arithmetic.

## Why a separate total for each direction is misleading

Read the seven exclusive counts as A, B, AB, C, AC, BC, ABC.

* (0,0,1,1,1,1,0) permits equality separately at 4 for AB and 6
  for AC and BC. The best common discrepancy is 1/6 at N=5.
* (1,1,1,1,1,2,2) has every visible pattern. Equality requires
  10 for AB and AC, 9 for BC. The common optimum is 1/6 at N=9.
* (0,0,1,0,1,1,0) with one unseen pulse gives N=4 and all six
  differences zero. Yet among pulses in C, A and B split the two
  cases between them. The conditional difference is −1. Pairwise
  independence does not imply joint independence or guarantee
  equality conditional on a third observation.

## Which counts are possible on three trains?

[compare.py](compare.py) reads the [fixed selection rules](plan.md#three-linked-pulse-trains)
and consumes marks in order. Each new column takes the next mark
of each list it contains. For every pair in that column, compare
its spacing from **every** earlier shared column with the
[T-4516 bound](../pulse-loss/proof.md). This is a necessary screen
for each pair. Simultaneous physical feasibility for all three
receivers is unresolved. The first search can prune prefixes only
when even matching every possible remaining pair cannot approach
the best score within one and the shortest remaining completion
cannot attain the smallest union.

[independent.py](independent.py) instead identifies triangles
directly from degrees and edges. It chooses ordered subsequences
separately for each pair, rescales the spacings to integers,
requires the three links of each triple to be transitive and tests
the contracted order graph for cycles. If acyclic, a topological
order supplies columns. This also explains why pairwise maxima
alone need not suffice. [trade.py](trade.py) checks equality of
the entire sets of feasible tables against column enumeration
without pruning, for every triple and both allowances.

Pool by adding one table from each train. The score of a pooled
table is AB+AC+BC+3·ABC using exclusive cells. The later
[count comparison](relaxation-plan.md) lets the three pair totals
x,y,z vary from zero to their individual maxima within each train.
For a chosen three-way count g, the pair-only counts are x−g, y−g,
z−g. The A-only count is the A length minus x+y plus g, with
analogous formulas for B and C. Keep exactly the nonnegative tables.
Each can be ordered if times are ignored. The program verifies that
all timed tables remain possible. When applying the floor, require
x,y,z≥3 before pooling. The common N search is identical in both
analyses.

For these equal-size lists, exact equality requires all three
overlaps to equal a common h with hN=225. Because N>15 and h
is an integer dividing 225, the largest possible h is 9. Hence
at most 27 agreements. A witness at N=25 reaches the bound under
both timing allowances and floors. This explains why the cost for
exact equality follows from counting even though the ten-point
threshold depends on the individual timings.
