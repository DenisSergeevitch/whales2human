# Which comparisons can change together?

[T-4445](https://github.com/DenisSergeevitch/whales2human/pull/4445)
· [Plan](plan.md) · [Results](README.md) · [Code](margin.py)

## Turn a sum over pairs into a sum over calls

A vertex is a decided, uncontradicted joint call. Put a potential edge
between calls in the same paired excerpt whose first-tag starts differ
by at most 30 s. This graph is held fixed across the sensitivity checks.
An edge between equal labels has zero weight now but could count after
a label change. When timing is perturbed, keep the same eligibility.

Write r_i = x_i − q y_i, where x and y are the two printed starts and
q is the relative clock rate. A constant offset cancels within each
comparison, so an excerpt-specific offset is allowed. Write z_i = 1 for
A and 0 for B. Let f(t) be +1 above τ = 0.1 ms, −1 below −τ and 0 on
the closed tie interval. Orient potential edges by any ordering i < j.

    D = Σ (z_i − z_j) f(r_j − r_i) = Σ z_i w_i,
    w_i = Σ over neighbors j of f(r_j − r_i).

The second equality uses oddness of f. This contrast is agreements
minus disagreements. Reversing every label reverses D. It is not a
fixed fraction because the number of opposite-label pairs can change.

At fixed q, changing call i from A to B lowers D by w_i. The reverse
change lowers it by −w_i. Sort these reductions in descending order
and take the positive part of the largest k to find the worst score
within k changes. If every excerpt must keep its two counts, a change
requires a partner. Within each excerpt choose the largest A weights
and smallest B weights. For h exchanges the best reduction is the sum
of the first h differences between these sorted lists. The successive
differences are nonincreasing, so the largest positive differences
can be pooled across excerpts, resolving ties within an excerpt in
prefix order. Each exchange uses two changed calls.

## A maximum comparison set without repeated events

Now keep the original labels. For each rate build the bipartite graph
of opposite labels with nontied comparisons. Process one side vertex
by vertex. Index a table by the **set** of used vertices on the other
side. For each such set keep the smallest and largest score. The next
vertex can be left unmatched or assigned to one unused neighbor.
Every matching arises by those decisions, and further choices depend
only on the used set. Among final sets of largest size read both
extremes. Repeat with favorable edges alone to get the largest number
of disjoint agreements. No disjointness claim implies independence.

## One rate, one shift per reading

Changing the two readings of call i by at most d in local seconds
moves its offset within ±(1+q)d. Every comparison from an A to a B
uses the monotone function f of B offset minus A offset. To lower
**all** these comparisons together move each A offset up by (1+q)d
and each B down by (1+q)d. All shifts can be attained simultaneously
by opposite movements of the two marks at each call. Reverse for
the upper bound. These choices do not depend on the neighbor.
There is no assumption of independent mark error or of a distribution
of shifts. The bounds are for a box of possible errors including
coordinated signs. Physical trajectory restrictions are absent.

At fixed d each comparison can change only when a linear function
of q reaches ±τ. Test both rate endpoints, every crossing and one
point between successive crossings. Include every same-label potential
edge for the label-change calculation. For shifts or matchings with
fixed labels only opposite pairs are needed. This is a finite exact
search including equality. Since increasing d enlarges the box,
binary search finds the first whole microsecond at which the minimum
D reaches or passes zero.

Use a single rate throughout one tag pair and date. At a given rate
add the excerpt scores before optimizing over rates. For a budget of
edits, minimize over rate separately at each budget. Then compare
all splits of each budget between the independently timed pairs.
A multitag date might duplicate an underlying event. The analysis
checks that no row enters two held decisions. All comparisons carrying
the original direction in this sample are on a single tag pair.

## Whole calls

These two calculations were added under the
[exploratory follow-up](coverage-plan.md).

For deletions, enumerate subsets of assigned calls in each excerpt.
Remove every incident edge and recompute D. Count the nonties left
and whether the excerpt contributes any. Index by number deleted,
remaining nonties capped at ten and contributing excerpts capped at
two. Keep the lowest score per state. Adding state counts with those
caps and minimizing over all decompositions preserves the least score
for each eligibility requirement. As before, combine excerpts at one
rate, optimize over the rate, then combine independent pairs.

For additions, prescribe a new call's first-tag time strictly inside
the observed span, avoiding exact 30-second boundaries. Its second
reading is not constrained by a recording model. Place the new A
offsets above all existing offsets by more than τ and new B offsets
below all existing ones by more than τ. Every new opposite-label
edge can then count against the direction.

Partition the interior of each excerpt's span at the old first-tag
times plus and minus 30 s. Within an open piece I let B(I) be the
number of existing B calls within 30 s. Likewise A(J) on a piece J.
For a new A calls and b new B calls the greatest possible number of
new unfavorable edges is

    max over I,J of a B(I) + b A(J) + ab 1{distance(I,J) < 30 s}.

For a,b positive, average the expression over a uniformly chosen
new A and a uniformly chosen new B. The first two terms count all
their respective edges to old calls in expectation. The third term
bounds the new cross edges since distance between the pieces is a
lower bound on distance between the actual calls. The greatest value
bounds this average. Conversely choose a maximizing pair of pieces.
If their distance is under 30 s, choose two small neighborhoods
inside them whose cross distances are all strictly under 30 s. Put
each new role in its chosen neighborhood, at distinct times. This
attains the bound. If their distance is at least 30 s no such edges
count. For a or b zero choose just one piece maximizing its neighbor
count. An excerpt of zero span admits no additions.

Compare every split into the two roles and every split of the budget
across excerpts. Capacity is independent of q, since hypothetical
offsets are unrestricted. Subtract the largest capacity from the
original minimum D. This is an exact graph calculation. It says
nothing about actual durations, movement, matching success or
whether a missing call would receive a pulse assignment.

[Short tests](verify.py) use direct enumeration of complete label
vectors, all subsets of edges, timing corners and small placements.
