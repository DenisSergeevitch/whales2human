# Why the erasure cost is sharp

T-4420 · [Question and data](README.md) · [Plan](plan.md)

## Reduce each block

Let $S$ count switches, $a,b$ count zeros and ones and
$U=2ab/(a+b)$, zero for an empty block. The scores add across blocks.
This is the expected switch count in a uniform ordering of those counts.
Each of the $a+b-1$ adjacent pairs has probability
$2ab/[(a+b)(a+b-1)]$ of unlike roles when the length is at least two.

Adding a copy of a neighboring bit next to it leaves $S$ unchanged and
does not decrease $U$. For example, adding a zero increases $U$ by
$2b^2/[(a+b)(a+b+1)]$ at positive length.

1. Restore any deleted row $i$ at an admissible time close to $t_i-D$
   and earlier than the lower time bound of every later listed survivor.
   This is possible for $D>0$ with strictly increasing listed times.
   Avoid the finitely many existing times. For $D=0$, use $t_i$ and move
   missed starts inside their original open intervals to avoid ties.
   No survivor newly overtakes $i$. Row $i$ itself was already charged.
   If a gap splits, the two new gaps each have at most its old number
   of misses. Its left owner can only lose a charge. Choose the restored
   role to copy an adjoining corrected event, including a missed one.
   In the empty block any first role works. Repeating this restores
   every deleted row without increasing the cost or $S-U$.
2. After each charged nonterminal row, fill the corrected gap to capacity
   $c$ with extra copies of that row's role immediately after it.
   This needs no extra charge. There is room in every open time gap under
   the plan. No misses may be attached to the last row.

Thus at any **upper** budget it is sufficient to keep all rows and
allow a charged nonterminal packet to emit any $1+c$ bits. The last
packet emits one bit and is charged only if flipped. When $c=0$ this
allows an unnecessary charge on an unchanged, non-overtaking row. It
represents a completion within budget. An unnecessary charge at the
first erasure would contradict its minimality. Strictly positive minimum
spacing, anchored packet contents or separate budgets for individual
faults would require revisiting this reduction.

## Attain the orders

A corrected permutation is possible precisely when every inverted pair
$i,j$ with $i>j$ and $i$ emitted first satisfies $t_i-t_j<D$. Equality
would force a tie or worse. For sufficiency take $D>0$, and choose
$\epsilon$ to be the smallest of $D$ and all $D-t_i+t_j$ over
inversions, divided by one plus block size. Work backwards, setting
each corrected time to the smaller of its listed time and the next
corrected time minus $\epsilon$. Use the listed time at the end.
The time at a position is the minimum over its own and all later
positions of their listed deadlines less the distance in positions
times $\epsilon$. Each candidate exceeds the position's lower bound
by the choice of $\epsilon$. The identity order suffices at $D=0$.

At any prefix the first pending row can always go next. Any other row
can go next exactly when its time is less than $D$ beyond the first
pending deadline. It must pay one charge as an overtaker. The remaining
rows may still follow in listed order. An overtaken row incurs no
charge solely for being overtaken.

## Two implementations

[packets.py](packets.py) stores a pair of integers per pending set
and cost. Each integer represents possible $(b,S)$ with a given
last bit. Bit $wS+b$ signifies reachability, where $w$ exceeds the
largest possible repaired length. Each append shifts by one for a
one and by $w$ for a switch. Both initial last bits are free, so a
first switch can always be avoided. With original length $m$ and
$k$ charged rows before the terminal row, the repaired length is
$m+ck$. For each $S$ only the reachable $b$ nearest to half this
length matters. Combine candidate costs over blocks by exact minimum
sums on a common denominator. Discard any offer no better than a
cheaper offer in the same block. Trace a path back to a corrected order,
verify the strict times including interior misses, recount the actual
charges and compare exact scores. Only aggregates leave the calculation.

[reverse.py](reverse.py) instead builds a suffix right to left with
deletions and optional empty gaps explicitly allowed, for $c=1$.
It uses a full feasible permutation even for deleted rows. Any survivor
order admits such an extension by inserting deleted rows at admissible
distinct times. Their places have no effect on the cost. The state
tracks pending rows, suffix length, ones, cost, leading role and the
smallest listed index of a suffix survivor, or emptiness. That index
can be capped just above all pending indices. It determines whether
prepending a new survivor incurs an overtake. Each state retains
minimum switches. The implementation uses bounded unsigned bytes
with a size guard. [verify.py](verify.py) compares every block profile
through the main crossing, combines blocks with fractions in reverse
order and checks both sides of both primary boundaries.

The same verifier tries all survivor permutations, binary roles and
allowed hidden strings in 222 small examples with times ranging from
equality at the inversion limit to several possible overtakes. The
checks include $c=0$ and $c=3$ for the forward method.

**A counterexample to ignoring order.** On artificial roles 010101
at times $i/100$ seconds for $i=0,\ldots,5$, the minimum score with
one bad packet, $c=1$ and fixed order is $1/7$. At $D=0.2$ row 2
can overtake row 1 and own a hidden zero after it. This produces
0001101 with $S-U=3-24/7=-3/7$. The absence of a threshold change
when varying $D$ on these two field rosters is a numerical finding.
