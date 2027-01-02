# A certificate covering all optimal assignments

[Plan](plan.md) · [Original methods](methods.md) · [Verifier](bounds.py)
· [Saved integers](certificate.json) · [Checks](bounds.txt)

The earlier [#3349 price argument](https://github.com/weals-theater/whales2human/blob/722ca1f4b0b74b90498cc76b8e63bf9900640e8e/experiments/joint-paths/prices.md)
can also rule out individual matches inside an optimum. That is the
main shortcut here. It handles all cells directly, including crossings.
We never sort an old path into a different pairing or restrict its
measured lag to the new path's window.

## Charging a match

Use the notation of [the plan](plan.md). A cell `e=(i,j)` pairs A
index `i` with B index `j`. Within one path any two cells must satisfy
$|\Delta y|\le 2+0.006|\Delta t|$ for lag $y=B-A$ and midpoint
$t=(A+B)/2$ in milliseconds. The verifier works in integer ticks.

For an integer scale $s>0$, nonnegative prices $p_i,q_j$ and optional
signed cell adjustments $g_e$, give a selected cell residual weight

$$r_e=s-p_i-q_j+g_e.$$

Each mark is used at most once. For the binary selection indicator
$x_e$, subtract $g_e x_e$ from the total price. If the indicator
is unknown, charge $\max(0,-g_e)$ instead. Thus a solution of size
$F=M_2$ must collect residual weight of at least $sF$ minus this
adjusted total of all endpoint prices. Reusing the first price vector
of #3349 for screening is valid even outside its original branch.
We treat **all** its binary adjustments as unknown and recompute the
bound on the full candidate pool.

## An upper bound for one path

Set $u=1000y-6t$ and $w=1000y+6t$. When both coordinates increase
by strictly more than 2,000, two cells cannot share a path. This is
transitive. Make as many copies of a cell as its positive residual
weight. Ignore nonpositive cells. Partition the copies into chains
of this strict order. A path collects at most one copy per chain.

`chain_count` processes cells by increasing $u$. A copy becomes an
available predecessor only when the $u$ gap is large enough. Consume
each predecessor at most once and only with a valid $w$ gap. Count
starts whenever the demand exceeds available predecessors. Any such
cover gives an upper bound, so optimality of the greedy rule is
unnecessary.

## Removing impossible old cells

If a cell is selected, the rest of its own path lies among compatible
cells. The other path can use the whole pool. Add the two weight
bounds. Include a negative contribution from the selected cell even
when the cover omitted that cell. In later passes remove the selected
endpoints from both pools and add the cell's weight once. Discard
a candidate only when that total falls strictly below the required
weight. Every discarded candidate was impossible in the incoming
pool, so this reasoning can be repeated.

For speed, `screen` first tests groups. For a rectangle containing
the candidate cells, drop points wholly below its lower left or
wholly above its upper right, in both cases by more than the margin
in both coordinates. The remaining set contains every possible same-path
neighbor. Split an inconclusive group and test each half. In the
second full case the successive pools have 96,721, 500, 497 and
497 cells. Every cell in an optimum survives.

## Bounding omissions and new paths

The first full case needs only the upper bound $D=M_3-M_2=1$.
For the other three cases, each entry of [certificate.json](certificate.json)
gives a pair of omission envelopes, a list of excluded old cells and
a proof tree. Let $O$ contain the marks outside the envelopes, and $B$
the excluded cells. If an optimum omits any required mark or uses
any excluded cell, then

$$\sum_e h_e x_e \le |O|-1,\qquad
h_e=|\{\text{endpoints of }e\}\cap O|-\mathbf{1}_{e\in B}.$$

A branch node consists of a cell followed by both children, zero
then one. A leaf gives scale, concatenated A and B prices, nonnegative
penalty $d$ and optional signed adjustments. Add $d(|O|-1)$ to the
total price and subtract $d h_e$ from each residual. Under the
displayed inequality this still gives a valid upper bound. In every
leaf the new required weight exceeds twice the one-path cover. Hence
no violation is possible. This takes 1, 24 and 2 leaves respectively
in the order of the file.

For an upper bound on the third path, allow all marks inside each
envelope to be simultaneously free and enumerate every compatible
clique on them. For a lower bound, `guarantee` exhibits groups with
fewer potential partners than members. Each group leaves at least
one free mark. It tests **every** cross-choice of the required groups
for distinct endpoints, the lag window and the pairwise inequalities.
This rules out an optimum blocking all those paths at once. The two
bounds meet at every width. With unrestricted offsets $L=H=D$,
so the conditional test for recoloring when $H<D$ does not arise.

## The 96 sets

A post-score inspection of the second full input gives a more specific
description. Zero-based groups with fewer candidate partners than
members are as follows.

| Recorder | Six groups, one omission per group |
| --- | --- |
| A | {14}, {45,46}, {51,52}, {136}, {212,213}, {257,258,259} |
| B | {45}, {50}, {100,101}, {135,136}, {213}, {245} |

There are exactly six unused marks per recorder. Thus each group
contributes exactly one, permitting at most $24\times4=96$ choices.
For each choice swap the corresponding omitted and occupied indices
of the `joint` witness. Build two legal paths on that pair set by
putting each cell, in increasing lag, on the first path if it fits
and the second otherwise. Verify all pairs and omissions directly.
This produces a witness for every choice. Constructing these different
starting assignments is separate from extending each frozen assignment.

For each set we then enumerate all triples on its six by six unused
pairs. Two qualify in each set, 16 distinct triples overall.
Every triple crosses three annotation rows per side. The verifier
checks the two close groups and prints their separations. This is a
description of where the original score comes from. It adds no new
threshold to the test.

## Finding and checking the proof

Initial full linear programs hit time limits. A program restricted to
nearby old cells helped locate candidates but could not certify them.
The price screen above made a full proof practical. SciPy 1.17.0 and
NumPy 2.3.5 were used to search for witnesses and prices. On surviving
cells we used the [height relaxation](methods.md#deterministic-bounds-over-all-optima),
the violation inequality above and binary splits. Rounded dual
coefficients for endpoint capacities, the violation and branch rows
suggested the saved integers. The chain cover replaces the numerical
height multipliers. No solver or tolerance enters verification.

The changes concern proof efficiency. The planned score, generators,
windows and comparisons are unchanged. The exact inventory of
omissions and the two close groups were found after looking at the
results. The [synthetic checks](test_bounds.py) independently enumerate
unions of paths using interval propagation, including a case where
an actual change of old pairs is necessary.
