# Exact search under the stated assumptions

[T-4441](https://github.com/DenisSergeevitch/whales2human/pull/4441)
· [Plan](plan.md) · [Results](README.md) · [Code](switches.py)

## One affine map for every selected path on a date

Write d for the symmetric tolerance per start. A wearer call at
(x, y) requires b ≥ x − d − q(y + d) for A or
b ≤ x + d − q(y − d) for B. These are separate weak conditions
in a relaxed arrival model. It does not impose physical constraints
from one call to the next.

At a fixed clock, 00 belongs to an outsider at minimum Hamming cost.
10 costs zero if A is possible and otherwise costs one by replacing A
with an outsider. Replacing A with B instead would cost two. The rule
for 01 is symmetric. At 11 at least one of A or B is always possible
because q is positive and the two offset bounds overlap. Either
available wearer costs one, while an outsider would cost two.
There is no coupling across calls given the clock. Thus at a global
minimum each mark must have this local minimum cost.

Fix any minimizing assignment temporarily. Every A lower bound must
be no greater than every B upper bound. These are linear inequalities
in q on the allowed closed rate interval. If feasible, there is an
endpoint of that interval or an equality of one lower and one upper
bound at a feasible rate. Identical lines impose no rate restriction.
At a rate endpoint choose b on any binding finite boundary of the
feasible offset interval, even if it is unbounded on the other side.
With no wearer assignment at all any offset works. Moving the clock
this way keeps the same assignments feasible at the same edit count.
If their local minimum were to decrease, the supposed global minimum
would not be minimal. This covers boundary ties without a grid.

The code enumerates those finite witnesses, using integer arithmetic
for q = u/v and b = w/v in ticks. It keeps all masks of minimizing
assignments at the witnesses. Some masks may contain others.
Their number has no interpretation as a frequency or a count of clocks.

### How precise would the starts have to be?

This part follows the [exploratory follow-up](sensitivity-plan.md).
To avoid additional edits keep all 10 marks on A and all 01 on B.
The double positives never force extra edits. Write

    L(q) = max over 10 of (x − qy),
    U(q) = min over 01 of (x − qy).

If either set is empty the required allowance is zero. Otherwise the
least d at fixed rate is max(0,L−U)/(2(1+q)). Split the rate interval
at all crossings of any two of the lines. On each closed piece the
numerator is linear, possibly zero. The derivative of the ratio has
constant sign or is zero throughout. Testing endpoints suffices.
[The check](sensitivity.py) also uses t = q/(1+q). For every choice
of a 10-mark i and a 01-mark j the constraint is

    (x_i − x_j)(1−t) − (y_i − y_j)t ≤ 2d.

Intersect the resulting one-dimensional intervals. The exact
threshold passes and the previous whole microsecond fails.

## Count the same unnamed source each time it returns

On a path of n events let c_j count calls from source j and e_j
count adjacent equal pairs of that source. In a random permutation
the expected changes are n − Σ c_j²/n, by counting ordered neighbors.
There are n−1−Σ e_j changes. Thus the excess S satisfies

    n S = −n + Σ (c_j² − n e_j).

The wearer part and the outsider part separate **at a fixed mask**.
For the two wearers record the running number of A calls and the
previous role. For each such state retain the least and greatest
number of equal adjacent wearer pairs. The next increment depends
only on the previous role and the new role. At the end both wearer
counts are known from the A count and the fixed number of wearer
positions. This gives both extrema.

### Minimum over all partitions of the unnamed calls

Using the same name on separated constant pieces cannot improve the
minimum. Split the name into distinct ones for the pieces. Equal
adjacent pairs are unchanged, the square sum decreases. For k outsider
positions in a contiguous stretch, split into m constant pieces with
different names. This fixes k−m equal pairs. The squared counts are
least when the sizes differ by at most one, since transferring one
from the larger to the smaller lowers the sum otherwise. For
k = ma+r use (m−r)a² + r(a+1)². Take the least contribution over
m from 1 to k and sum over stretches.

### Maximum over all partitions of the unnamed calls

Alternate two outside names, starting every stretch with the first.
If the lengths are k_i, their counts are

    M = Σ ceil(k_i/2),   N = Σ floor(k_i/2).

There are no equal adjacent outsider calls. We show the contribution
M²+N² cannot be improved. Let u count odd stretches and v even ones,
so M = N+u, v ≤ N. If no name occurs more than M times, concentrating
as many counts as possible on one name and the rest on a second gives
the stated upper bound on the square sum. There is nothing more to
show if N = 0.

Otherwise the largest count is M+d for 1 ≤ d ≤ N. Even concentrating
all other positions on one name increases the square sum by at most
2d(u+d). The path length satisfies n ≥ 2N+2u+v−1 because stretches
must be separated. In a stretch of length k with an excess h above
ceil(k/2) for the largest name, there are at least 2h equal pairs
when k is odd and 2h−1 when even. Indeed the remaining positions
split that name into at most one more run than their own number.
The bound is also at least h when h is positive. Summing gives at
least max(d, 2d−v) equal pairs.

For d ≤ v the cost n d is at least 2d(u+d), since
n ≥ 2u+2v when v ≥ 1. For v ≤ d ≤ N the function

    n(2d−v) − 2d(u+d)

is concave. It is nonnegative at d = v by the previous case, or
zero if v = 0. At d = N it is at least

    2u(N−v) + 2N(N−1) − v(v−1) ≥ 0.

Thus any additional square sum is paid for by at least as large a
penalty for repeats. The alternating construction is optimal.

## Insertions and pooling

For a path try one extra position in each internal gap, as A, B or
an unnamed source. The last choice can be new or coincide with any
other unnamed source. Rerun the whole calculation with the new n.
At fixed mask, each path can have unrelated outsider names to all
other paths and contributes separately. For a budget h take the h
most helpful path improvements, padding with zero when an insertion
would not help. Minimize and maximize at every h over all the masks
from the date's least costly clocks. Only then combine dates by
testing all splits of h between them. The minima and maxima are
attained in this model. Intermediate values need not be feasible.

[Independent finite checks](verify.py) enumerate assignments and
all unnamed partitions on short paths. Separate elimination of b on
artificial clocks checks every minimizing assignment, including ties,
and a direct two-date calculation checks all insertion budgets.
