# A bound that works for sets of any size

Suppose a tag has 70 calls with the same click count. A triple
analysis asks about 54,740 sets. Allowing every size gives more than
a sextillion sets. A usable pair does not certify the rest and
three calls can work where every pair fails. The following test can
exclude whole families at once. It needs no movement scores.

## A positive example gives a lower bound

The [plan](plan.md) defines the possible dips $V_i$ and the nuisance
columns $N_i$ on call $i$. Let $w_i$ be its signed weights on the 61
times. The rows sum to zero across calls at every time and each
$w_i^T N_i=0$. Their absolute sums are at most one. The test requires
gain at least $g=0.00010001$ on **each** call and each permitted dip.

For retention between $a$ and one, a sample with positive weight
contributes least if it retains fraction $a$. A negative weight
contributes least if it retains the whole dip. Put
$w^+=\max(w,0)$ and $w^-=\max(-w,0)$ coordinate by coordinate.
It suffices to check

$$
(a w_i^+ - w_i^-)^T v \ge g \quad (v \in V_i).
$$

The overlap on each time window is affine between consecutive
lines where an interval endpoint crosses a window edge. The gain
is affine there too. It attains a minimum at some vertex in that
cell. Checking every vertex covers the continuous range, as in
[#3381](https://github.com/DenisSergeevitch/whales2human/pull/3381).

A disjoint packing is a list of valid positive examples with all
same-tag starts more than 18 seconds apart. It establishes a lower
bound by direct construction.

## One common profile can exclude every subset

For each call take a mixture $m_i=\sum_v z_{iv}v$ with
$z_{iv}\ge0$ and $t_i=\sum_v z_{iv}>0$. The mixtures can differ
and need not be normalized. Seek a **single** vector $b$ and separate
coefficients $u_i$ with

$$
a m_i-\epsilon t_i \le b+N_i u_i \le m_i+\epsilon t_i,
\qquad \epsilon=0.0001 .
$$

The tolerance on each coordinate is justified by the absolute
weight budget. For any member of any qualifying subset,

$$
w_i^T(b+N_i u_i)
\ge (a w_i^+ - w_i^-)^T m_i - \epsilon t_i \|w_i\|_1
\ge (g-\epsilon)t_i > 0 .
$$

But summing just over the proposed members gives zero. The nuisance
terms cancel separately. The $b$ terms vanish because the selected
rows sum to zero. No nonempty subset can work. This bound excludes
even subsets whose traces overlap. Its small tolerance is also why
it cannot rule out gains below the specified floor.

## Counting without an independence assumption

Partition by tag and click count. Remove a set of individual calls
and verify that every remaining class is impossible. Then every
admissible comparison must use a removed call. No two disjoint
comparisons can use the same one. The number of removed calls
therefore bounds the whole packing from above. Overlap, shared
wearers or dependence among calls cannot increase this upper bound.
The argument does not equate disjoint traces with independent
behavioral evidence.

Several shorter arguments can replace the common profile calculation.
As in [#3439](https://github.com/DenisSergeevitch/whales2human/pull/3439),
write $H[x,y]$ relative to three seconds after the first click.
A duration within .15 s of zero or of its pace $p$ admits a
protected pulse. If $p\le1$ and the duration is within .15 s of
$p/2$, exchange the right ends of the two-second pulses centered
at zero and $p$. Both new intervals have center $p/2$ and legal
widths, and their sum equals two protected pulses. Such a call
cannot participate. These obstructions still apply when samples
can be attenuated, because full retention is allowed.

A class with only one remaining call is too small. If durations
span at most .30 s, one common two-second pulse is possible on
every call. The sum of its scores must vanish. Another certificate
uses intervals of allowed widths satisfying

$$
H[-t,t+2L] - H[-t,t] = H[t,t+2L].
$$

If every member allows center $L$ or $t+L$ and $L,t,t+L$ all
belong to $[.5,1.5]$, each row must give the last interval a
positive score. A short call achieves that by subtracting the
protected onset pulse. A long call requires it directly. This
also rules out every subset.

## A two-pulse identity for a continuous range

There is another shortcut. It emerged while seeking the cover.
For $(L,t)=(1,.5)$ or $(.9,.6)$, let

$$
B=H[t,2L]+H[0,t+2L].
$$

Both summands have center $L+t/2$. A different expression for
the same vector is

$$
B=H[-t,t+2L]+H[0,2L]-H[-t,t].
$$

The first two terms on the right are centered at $L$, the last
is protected, and every width is allowed. The identity follows
by collecting the endpoint contributions to the overlap integral.
Any call allowing either center gives $B$ a positive score. Therefore
**arbitrarily many calls with durations anywhere in .85–1.40 s**
cannot work together. The other choice of parameters gives the
same conclusion over .75–1.35 s. Each range must cover the entire
set on its own. For both, the onset pulse is an explicit control.
For the more general nested identity above, interpolate between
adjacent onset radii .1 s apart. Overlaps are affine between these
grid lines.

The short proof eliminates the five-click classes on sw090a and
sw090b after individually excluded calls are removed. This result
also holds for half retention. [verify.py](verify.py) checks endpoint
counts, centers, widths and duration membership with integers.

## Why a fourth call is needed on the second date

For sw078a with five clicks, 22 calls remain after the individual
exclusions. Three checks force particular members of any successful
comparison.

1. Removing 1434 leaves 21 calls excluded by a common profile.
2. Removing 1334 instead gives another 21-call exclusion.
3. Line 1434 rules out 1437 and 1438 by start spacing. After removing
   those two, omitting 1430 as well leaves 19 calls excluded by a
   third profile.

The three compulsory calls themselves admit a fourth exclusion
certificate, so no comparison of size two or three can work there.
The [four-call example](full.json) works at the original gain floor.
The first check is in the main upper bound. The remaining three
are in [controls.json](controls.json). Only the size argument uses
spacing. The main upper bound drops spacing entirely.

## Which deletions actually lower the maximum?

A four-comparison packing must use every member of the four-call
cover. Otherwise it would have only three calls to pay for four
disjoint comparisons. In particular, one comparison must use 1434.
The size argument on sw078a also forces 1334 and 1430.

The [supplement](deletions.md) asks whether this fourth comparison
can avoid 1320. Omit 1320 and all calls too close to any of the
three compulsory members. This leaves 15 candidates including the
three. For this branch use the full-retention inequality with a
separate error on each call,

$$
e_i = \max_j |(m_i-b-N_i u_i)_j|,
\qquad q_i=g t_i-e_i .
$$

Zero mixture mass is permitted here. If call $i$ participates,
its contribution to the sum of the common profile scores is at
least $q_i$. If it does not, its contribution is zero. With $A$
the three compulsory members, the exact check gives

$$
\sum_{i\in A} q_i + \sum_{i\notin A}\min(0,q_i) > 0.
$$

This contradicts cancellation on **every** choice of the other
members. Thus 1320 is necessary. The spacing rule is used only
after proving which calls must participate.

To show that no more calls are necessary, construct two additional
packings. In both use 762/840/1074, 444/644 and the same four
calls on sw078a. In the first add 817/1059/736. In the second
add 162/197/710/817/1030/1122. The intersection of the calls
used in these two packings and the original packing contains
exactly the seven proved necessary. Every other single deletion
therefore leaves a packing of size four. A necessary deletion
leaves three by dropping the affected comparison.

At half retention the intersection of 444/644 and 644/838/845
is the singleton cover. The same logic applies. The
[checker](deletions.py) verifies all of these tests directly
from the [additional certificates](deletions.json).
