# Why the bounds include every allowed repair

[Rules and inputs](plan.md) · [Measured margins](README.md)

Work in one fixed block. The listed times are distinct. A corrected
survivor may be as early as its listed time minus D and no later
than its listed time. The score to minimize is S−U, changes minus
the expected changes under a fixed-count shuffle. The sign of an
individual score has no population interpretation without a model.

## Deleting a row never beats allowing a wrong label at the same cost

Start from any legal repair including deletions. Restore each deleted
mark, taking the label of an immediate neighbor in the completed
order. It costs at most one flip. This does not change S and cannot
decrease U. Adding a one to a block with a zeros and length n
raises U by 2a²/[n(n+1)]. The other case is symmetric.

For D positive, a deleted row can take a time in its interval avoiding
the finitely many assigned times. For D zero the listed times are
distinct and insertions can be placed away from all of them. A
restored row either splits a slot or extends the order. Neither
increases the number already placed in any one slot. An empty
block can be restored with one constant label.

The [extra check with pinned ends](anchors-plan.md) also permits
restoration. Restore any deleted rows outside the surviving
endpoints at their listed times. An interior deletion has room
at its listed time or arbitrarily close before it. With zero or
one survivor there are no insertions to retain. This argument
would need to change for a required positive minimum spacing.

## Ordering the retained marks

For a proposed order of intervals [Lᵢ,Hᵢ] with Lᵢ ≤ Hᵢ, strictly
increasing representatives exist exactly when Lᵢ < Hⱼ for all i < j.
Indeed choose positive ε smaller than every (Hⱼ−Lᵢ)/(j−i) and
take each lower endpoint or the preceding time plus ε, whichever
is greater. At step j the result is the maximum of Lᵢ+(j−i)ε over
i ≤ j, at most Hⱼ. Necessity follows from strict order. For fixed
endpoints set Lᵢ=Hᵢ there and require the endpoint ranks.

Equal-width windows allow the rows of each **original** label to
remain in their original order. If two such rows cross, exchange
their assigned rows between the two times, leaving corrected
labels at those positions. The earlier listed row has both earlier
bounds, so both assignments fit. Flip costs and inserted starts are
unchanged. Repeat within each original label. In the fixed-endpoint
check apply this to the interior only.

Thus [repair.py](repair.py) merges two sorted sequences. At each
position either head is available if its lower endpoint is strictly
before the other head's upper endpoint, or no other head remains.
This tests all later upper endpoints. For fixed ends, both interior
lists are already strictly within the listed span before any shift.
An order satisfying the interior tests can still be placed after
the fixed first time and before the fixed last time.

When D varies, admissibility changes only immediately **above** a
positive within-block time difference. A reversal at exact equality
would require a tie. The search in [combine.py](combine.py) checks
the strict boundary and the next open interval.

## A formula for any capacity

Suppose n ≥ 2 retained rows have already been reordered and relabeled.
Write b for the number of ones, h for the sum of the first and last
bits, and s for the number of changes at this point. Let m additional
starts contain j ones. Each internal gap has capacity c. Require
m ≤ c(n−1) and 0 ≤ j ≤ m. A cap equal to the full budget covers
the unlimited case. With fewer than two rows m must be zero.

The **minimum completed number of changes** at these counts is

    max( s, 2 ceil(j/c) − 2b + h, 2 ceil((m−j)/c) − 2(n−b) + 2 − h ).

To see this, there are b−(s+h)/2 gaps between ones, n−b−(s+2−h)/2
between zeros, and s mixed gaps. This follows by counting the two
sides of each bit, except at the ends. A mixed gap can absorb
either label, or both in the right order, at no added switch cost.
There are L=b+(s−h)/2 gaps that can hold ones without extra
switches. Each successive group of at most c excess ones needs a
gap between zeros and costs two switches. Zeros obey the symmetric
rule. At most one label has excess, since the total capacity suffices.

This cost is attainable. If both fit, fill as much as possible into
the matching same-label gaps and fit the rest into mixed gaps. If
ones spill over, fill all their free gaps with ones and place the
excess at one end of the remaining collection of zero gaps, packing
up to c per gap. The zeros fit the remaining space. Put all ones
contiguously within each paid gap. Reverse the labels for excess
zeros. Any finite assignment fits at strictly interior times.

For given b,h, flip count and merge state, the formula is monotone
in s. This justifies retaining the fewest changes when appending
either corrected bit, tracking the first and last bits and the
number of ones. Complementing the corrected word and all inserted
bits keeps the score and changes e flips into n−e. With an upper
budget there is no need to pay more than floor(n/2) flips.

### Maximizing the shuffle mean minus the changes

For evaluation only, call the smaller class ones, so b ≤ n/2.
Write T=n+m. Its best possible balance occurs at

    y = min(m, floor(T/2)−b).

At y the zero capacity suffices. For s positive, at least n−b gaps
can take zeros without extra changes, and m−y ≤ ceil(m/2).
For s zero all original bits are zeros. Choosing more than y ones
does not improve U and cannot lower the penalty.

The best choice up to the free limit is min(y,cL). For c=1 any
paid change of one extra bit costs two changes and improves U by
strictly less than two. For a larger cap the best paid choice fills
its last paid gap or reaches y. At a full boundary j=cq, q ≥ L,
the objective U−S as a function of q is

    2(b+cq)(T−b−cq)/T − s − 2(q−L).

Its vertex is ((c−1)T−2cb)/(2c²). Test the two neighboring
integers with cq clipped to [cL,y] if that interval exists, and
test y itself. The program compares integer numerators at common
denominator T. [tiny.py](tiny.py) also tries every j on larger
examples.

## Combining the budgets

After processing k blocks let Bₖ(e,m) maximize U−S under both
budget ceilings. B₀ is zero everywhere. For each attainable
local cost (i,j), add its best local gain to Bₖ₋₁(e−i,m−j) and
take the maximum. Costs that never improve the gain at equal or
lower prices are unnecessary. This enumerates allocations across
blocks, including correlated errors concentrated wherever most
damaging.

The primary calculation uses integer billionths, rounding each
gain **down**. Before any length shortcut the true optimum is at
least the computed value and strictly below it plus one tick per
block. That interval remains valid after maximization over all
allocations. Coefficients and sums for these inputs fit signed
64-bit integers. All reported signs are certified before printing.

For c above one we save computation by considering at most n added
starts per block, checking an upper bound for **all** longer
repairs. In a block with m > n, again name the smaller retained
class ones. If at least n−2b ones were added, keep just n−2b
added ones to reach exact balance. Removing bits cannot increase
S. The new U is half the new length, so the loss in U is at most
half the number removed. If fewer were added, remove all added
zeros instead. Ones stay in the minority. Removing one zero from
length t with a ones then reduces U by 2a²/[t(t−1)] < 1/2.
In both cases all remaining insertions still fit.

For the trimmed table B, an upper bound on the untrimmed gain
before adding the rounding allowance is therefore

    max over 0 ≤ j ≤ m of B(e,j) + (m−j)/2.

The code asserts that this bound agrees with B(e,m) at the
reported minima. It checks each previous integer budget for
strictly positive excess, and reconstructs and rescores the orders
and times on both sides. A failed bound would require a wider
search. The independent program uses neither trimming nor this
bound.

## Fewest displaced starts

The [later calculation](moves-plan.md) charges a moved surviving
start once. Undo one move in the order, keeping the corrected
label of that row. Removing a bit can only lower or preserve s.
Reinserting it anywhere adds at most two. The endpoint sum h
can change by at most two. Each term in the completed change
formula therefore increases by at most two at fixed b,m,j.
Replace the inserted bits optimally at the new order. Their
label counts and hence U are unchanged.

If k starts moved, the others retain relative order. In at most
k relocations the surviving order can be returned to the listed
one. For instance keep the unmoved subsequence as anchors and
insert each remaining row in its required place relative to the
anchors and those already positioned. No intermediate timing
claim is needed. The final order is feasible with all delays
zero. Deleted rows can stay deleted. Thus erasure requires at
least ceil(A/2) moved starts when the minimum excess without time
edits is A > 0.

[moves.py](moves.py) starts from a zero-delay solution. Swapping
the middle pair of alternating binary quartets saves two changes
when the middle gaps are strictly shorter than D. Use disjoint
swaps separated by at least one unchanged position, with neither
swapped row relabeled. Advance the later row to the midpoint
between the earlier one and the larger of the preceding time and
its own lower bound. Keep all other times fixed. The reconstruction
also verifies every inserted bit still fits and the completed
count achieves the full saving. The search need not find every
sparse possibility. Here it attains the lower bound on both panels.

## Independent calculation

[independent.py](independent.py) rereads the source in decimal
seconds. It takes any remaining row whose lower time precedes
the earliest remaining upper time, also allowing crossings within
an original label. The earliest row itself is always available
in the unconstrained case. The anchored variant enforces the end
positions. For a given set of rows already taken, flip count,
insertions, total ones and previous bit, keep the fewest changes.
After the first position, emit either the next corrected bit alone
or a zero or one just before it as well. This explicitly inserts
into slots at capacity one. It uses the restoration argument but
no gap formula. It rounds S−U down, in the opposite direction
to the primary calculation, and combines budgets with sliding
windows. [Direct enumeration](tiny.py) separately includes
deletions, all partial permutations and actual gap contents.
