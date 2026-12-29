# Reconstructing possible callers without changing any bit

T-4407 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Plan and source rules](plan.md) · [Results and replay](README.md)

## Finite number of other speakers

For a piece of $n$ calls, $m$ zeros, write $b_j$ for the number of
zeros assigned to other speaker $j$. Replacing zeros by these labels
can only **increase** the number of changes $S$. Let $J$ count those
new changes. They occur at adjacent positions both originally zero.

In a uniform permutation with speaker counts $a_i$, each ordered
pair of different tokens is adjacent in that order with probability
$1/n$. Hence the expected number of switches is
$U=n-\sum_i a_i^2/n$. Splitting also **increases** $U$. In numerator
units the change in excess $D=S-U$ is

$$
n(D_{\rm split}-D_{\rm pooled})=nJ+\sum_j b_j^2-m^2 .
$$

Local dispersion is $h=m-\max_j b_j$ or zero if $m=0$. Count each
other speaker separately even if two have the same frequency.
We never pool across pieces.

[Read the roster](roster.py), then [scan zeros](assignments.py)
in start order. Remember each speaker's count, the first future
zero index at which that speaker is free, and the previous zero's
identity. A speaker is free when its last call ends at or before
the new start. Since each earlier call on that same stream must
already have ended, one release index per stream suffices. Store
the smallest and largest $J$ and a path to each. Any two paths
with the same state have identical possible continuations. Only
the first unused anonymous speaker need be tried, by renaming.
When the second tag wearer is required, reserve a distinct color.
With no positive requirement, every feasible partition can avoid
that wearer entirely so negative requirements alone impose no cost.

Group by final count vectors up to renaming. In each dispersion
class minimize $D$, then maximize $D$ **within a minimizing count
vector**. For several minimizers retain the best such upper value.
These lexicographic objectives add across pieces. Convolving the
choices by total $H=\sum h$ gives the extrema under the same tie
rule. For any partial sum with fixed $H$, a worse pair can never
improve after the same continuation. This yields the first feasible
$H$, the first permitting $D\le0$, and the best value at any lower
cost. All ranks and signs are exact before display rounding.

For the [occupancy comparison](occupancy.py), repeat a separate scan
of **all positions** with all speaker names available. Keep all choices
including equivalent unused names. Carry a number of valid words $w$
and a total switch count $s$. Extending by a switch contributes
$(w,s+w)$ to the next state, otherwise $(w,s)$. At each vector of
final counts, division yields the conditional mean. Sorting the count
vector preserves that mean by symmetry. A shuffle of distinct tokens
with given counts induces equal mass on each word, including after
the occupancy restriction. Pieces without any overlap keep the
ordinary mean.

## Unlimited speakers

[The unlimited calculation](unlimited.py) needs the minimum at or
below each budget. Nominate one most frequent other speaker. Split
each remaining speaker into a distinct name per contiguous run.
The split preserves changes, occupancy and dispersion while weakly
decreasing the sum of count squares. Thus one reusable name plus
fresh runs suffice.

Remember the nominee's count and release, and the length of the
current other run, zero after the nominee. Extend the nominee, start
a fresh name, or extend the current other run when adjacent and free.
A count increment from $a$ adds $2a+1$ to the sum of squares. Charge
$n$ for each extra change between adjacent zeros. Keep one minimizing
path per state. It could finish with a different modal speaker.
Then the actual dispersion can only fall below the budget computed
from the nominee. Every retained path is feasible and every possible
solution was covered by some nomination at no greater cost. Hence
this gives exact minima **up to** each budget and the first crossing.
No paired maximum is claimed in this version.

Two direct checks are useful. To minimize dispersion, take a largest
nonoverlapping subset of zeros for one name, greedily choosing earliest
finishes. Its first choice can replace the first interval of any
optimal selection without shrinking what remains. Give every remaining
zero its own voice. To minimize $D$ with no budget, use one distinct
name per run. Separate zero stretches at ones and at mandatory changes
between overlapping neighbors. In a remaining stretch of length $L$,
any split into $q$ positive runs pays $n(q-1)$ for additional changes.
The count squares are minimized by run lengths differing by at most
one, by transferring one token from a longer to a shorter run.
Minimize over $q=1,\ldots,L$ for each stretch and add mandatory changes.

## Checks

[A second algorithm](verify.py) builds the overlap graph directly.
Its connected components are consecutive in start order, because a
component's union is an interval. Enumerate labeled colorings within
each component, then carry forward the set of attainable switch totals
as bits, the sum of those totals counting multiplicities and the number
of words. Compare the extrema, conditional means and both crossing
allocations against the first program. Reconstruct both orders and
verify all pairs of occupied intervals directly. Small artificial words
through length five include nonneighbor overlaps, boundary equality,
required and excluded speakers and infeasible assignments. They are
enumerated directly too. Both programs use the same screened inputs.
