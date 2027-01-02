# From an alignment to three moving points

Part of the [plan](plan.md). Assume straight, direct propagation in
a homogeneous medium. A speed bound holds on each body's entire
track, with no acceleration bound. A change of velocity at a knot
is permitted. Write $v=V/C<1$ and $K=((1+v)/(1-v))^2$.

## Necessity and order

For successive emissions with positive elapsed time $E$, let the
change in arrival time at one receiver be $D$. The path length can
change by no more than $V(E+|D|)$, so $|D-E|\le v(E+|D|)$.
This forces $D>0$ and

$$
(1-v)/(1+v)\le D/E\le(1+v)/(1-v).
$$

Consequently both receivers preserve order, and the ratio of
their elapsed times is between $1/K$ and $K$. The same holds
between any two retained emissions. With a common local error
radius, two corrected times out of nominal order can exchange the
nominal boxes assigned to them. Both are still within tolerance.
Thus free matching reduces to the sorted lists after deletion.

## A sharp test through the error boxes

Take retained nominal times $a_i,b_i$ in local units. Use an
arbitrary offset, suppressed below. The physical boxes have
horizontal coordinates $x_i^\pm=a_i\pm\mu$ and vertical ones
$y_i^\pm=q(b_i\pm\mu)$. For each pair $i<j$, put
$d=a_j-a_i$ and $e=b_j-b_i$. Define

$$
P=\max_{i<j}\frac{(d-2\mu)_+}{e+2\mu},\qquad
Q=\max_{i<j}\frac{(e-2\mu)_+}{d+2\mu}.
$$

An empty maximum is zero. We require $P\le K q$ and $Q q\le K$.
These inequalities follow by allowing the most favorable endpoints
for each increment separately. They also suffice for one common
graph of slope between $1/K$ and $K$ meeting all boxes. For each
point $(x_i^+,y_i^-)$ take a line of slope $K$ to its left and
$1/K$ to its right, joined at that point. Use the pointwise maximum
of these broken lines. It has the same two slope bounds and reaches
at least $y_i^-$ at $x_i^+$. It is at most $y_i^+$ at $x_i^-$:
a later broken line obeys this by the Q inequality, an earlier
one by P or directly if the horizontal boxes overlap. Its own
line does too. Continuity gives the intersections.

The least possible $K$ is $\max(1,\sqrt{P Q})$ when $q$ is free,
and $\max(1,P,Q)$ when $q=1$. For a given $K$ the permitted rates
lie in $[P/K,K/Q]$ intersected with the positive reals, with no
finite upper endpoint if $Q=0$. The speed infimum is
$C(\sqrt{K}-1)/(\sqrt{K}+1)$. Compare squared K by rational
cross-products before taking any roots.

The intersection intervals on this graph have ordered endpoints.
If a contact collapses two consecutive emissions, the box test is
only a lower bound unless strictly increasing contacts are verified.
For a constructive check, intersect each horizontal box with the
inverse image of its vertical box. If the resulting intervals are
$[l_i,h_i]$, any positive step no greater than the minimum of
$(h_j-l_i)/(j-i)$ for $i<j$ works by greedy forward placement.
Use a rational interior clock rate or an exact endpoint for a
fixed speed. Flag unresolved boundary ties instead of reporting
a physical witness. With disjoint boxes on either axis order is strict.

## A construction with no range cap

Let $D_A,D_B$ be **corrected**, positive physical time increments
between successive chosen contacts. Put

$$
E=\sqrt{D_A D_B},\quad
u=\frac{\sqrt{D_B}-\sqrt{D_A}}{\sqrt{D_B}+\sqrt{D_A}}.
$$

Place the source between two receivers on a line. On its emission
interval let the source move at velocity $-Cu$. On their respective
arrival intervals let both receivers move at $+Cu$. The slope test
gives $|u|\le v$. At the left receiver
$(1+u)D_A=(1-u)E$. At the right one
$(1-u)D_B=(1+u)E$. These are exactly the two changes in the
direct-path equations. By induction every contact is attained.
Start with the source at zero, early enough before both first
arrivals. Put each receiver at the corresponding signed distance
C times its first travel time at first reception. The finite total
motions can be bounded in advance and the initial ranges can be
made arbitrarily large to prevent crossings. Extend the tracks
constantly outside their specified intervals. All arrivals are
unique because the receivers are subsonic.

Thus an accepted strict alignment gives a mathematical counterexample
in this broad geometry. It can entail large distances, jumps in
velocity, and improbable reassignments. This construction does not
use depth, animal labels, the relative positions of actual recorders
or any field calibration.
