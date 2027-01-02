# Can we rule out a zero gain on every allowed reassignment?

T-4410 · Performed by: @weals-theater with OpenAI Codex

Yes for S19A with **date and type quotas**. The lower bound on
the mean held-date gain is +0.000391186 in natural log units.
The bound uses the data and rounding in the [plan](plan.md).
It does not cover rounding or identification errors beyond that model.
No inference about other samples follows from its sign.

This is the shortest replay of the certificate. Run [components.py](components.py)
as specified in the [replay guide](README.md#replay). It calls
[joint_projection.py](joint_projection.py) and [shared.py](shared.py).
The numbered steps below are successive relaxations. Each contains
**all** the original assignments. The bound is conservative.

## 1. Slope for each training set

Use a separate calculation after removing each scored date.
The names within one type form connected components. Join two
names if they occur on a common date within that type. No row
can cross components. Leaving a component together after removing
a date is safe even if it then splits.

Write X, Y, Z for the sums of centered squares of x, products of
x and y, and squares of y within one component. Center by name
and type. For any rational r, the centered scatter of y+rx is

$$
Q_r=Z+2rY+r^2X.
$$

Bound each projection separately by the [ordering argument](joint-proof.md).
For two directions $u<v$ the component has to satisfy

$$
\frac{L_v-U_u}{2(v-u)}
\le Y+\frac{u+v}{2}X \le
\frac{U_v-L_u}{2(v-u)},
$$

where L and U bound Q from below and above. Intersect all these
strips with the interval for X from the x projection. Use the
[planned grid](plan.md) of $r=\pm 2^j-c$ with $-4\le j\le4$
and $c=0,1$. This grid contains 0 and 1, so that first strip
and the interval for X give a bounded initial polygon. Intersect
by keeping vertices on the allowed side and adding each side's
crossing. Points and segments, including a zero component, are
allowed. All coordinates are fractions. A common pair (X,Y) must
satisfy all the strips in its component, even when separate
extreme bounds require inconsistent assignments.

The slope of interest is the ratio of the **sums** of Y and X.
Check that the sum of lower X limits exceeds the variance guard.
For any proposed slope b, the smallest possible sum of $Y-bX$
on this product of polygons is a sum of minima over component
vertices. Start at b=0 and replace b by the ratio of the selected
sums. If the residual is zero we have the minimum slope on this
larger set. Otherwise, after the first step the current ratio is
feasible on the larger set, so that the minimum residual is
negative and b strictly decreases. There are finitely many
vertex combinations. Thus the iteration terminates. Apply the
same logic with maxima for the upper limit. Round both limits
**outwards** to millionths.

This component calculation matters. Imposing the projection
inequalities only after adding all components left S19A
inconclusive. See the [earlier elimination](coupled-proof.md)
and [its output](balance.txt). We tried the component version
after seeing how close the lower bound was to zero.

## 2. One training mean for a whole test cell

In a held date each cell is a name and a type. The number k of
its held rows and n of its training rows are fixed by the quotas.
Every assignment therefore scores the same number of rows per day,
although **which** rows score can change. If n is below two, the
cell absorbs its k rows at zero total cost and contributes nothing
to the denominator. This keeps such names available in the
allocation. Omit dates with no scored rows, as planned.

For fixed rows, names and training means, the gain per held row is

$$
g_i=|y_i-\bar y|-\left|(y_i-\bar y)-b(x_i-\bar x)\right|.
$$

It is concave in b, so a lower bound for the sum at each of the
two training slope limits gives a lower bound throughout the
interval. The same endpoint is used for **all** types on a given
date before taking the smaller bound. Now fix one endpoint.

Use integer inputs $x_i,y_i$ in trillionths of a log unit and
the endpoint B in millionths. Put $M=10^6$,
$t=\sum y_i$ and $u=B\sum x_i$, summing over training rows for
this name and type. Obtain the extreme t values by summing the
smallest or largest allowed counts of y on each training date.
For each $a=-M,-M+M/8,\ldots,3M$ similarly bound $u-at$ by
sorting $Bx_i-ay_i$ on each training date. The result is a polygon
between a maximum of lower lines and a minimum of upper lines.
All t between the two extremes occur in the convex hull of feasible
training sums. Thus its vertical sections cannot be empty. We
permit other cells to choose their training rows independently.

Split this polygon at $t=n y_i$ for **every** held row of this
type. On each piece the first absolute value is affine and the
second enters with negative sign. For any subset of k rows,
its total gain is concave on that piece, and can be minimized at
a vertex. The candidate list consists of the top and bottom at
both extremes of t, every bend of either boundary and all the
cuts just specified. This covers line segments and points too.
At a vertex $(t,u)=(p/d,q/d)$ record the integer cost

$$
C_i=\left\lfloor
\frac{ M|dn y_i-p|-|M(dn y_i-p)-(dnB x_i-q)| }
{dn\,10^9}
\right\rfloor .
$$

This rounds **down** to billionths of a natural log unit, including
for negative gains. It is important to choose one vertex for the
whole subset. Allowing every row its own training mean gave
[weaker bounds](gain.txt).

## 3. Enforce the held quotas without trusting a numerical solver

Work within this date and type. Let $C_{jmi}$ be the cost for
name j, vertex m and held row i. Each held row must be used once.
For **any** integer prices $p_i$ the following is a lower bound
in billionths on the total cost

$$
 \sum_i p_i+\sum_j \min_m
 \min_{|S|=k_j}\sum_{i\in S}(C_{jmi}-p_i).
$$

Indeed, proposing any feasible partition in place of the inner
minima would cancel the prices exactly. To evaluate the bound,
take the k cheapest reduced costs for each vertex, then the
minimum across that name's vertices. The algorithm also tries
a separate minimum-cost assignment using the cheapest vertex
for each row individually, checking integer primal and dual
equality in [gain.py](gain.py). Use the largest verified lower
bound.

A floating-point linear program **only proposes prices**. For
each minimizing set found, constrain the proposed total for
that name plus the sum of its row prices to be at most that
set's cost. Repeat for up to 32 rounds. Integer reevaluation
checks all vertices and all subsets through the k smallest values
at every proposal. It remains valid if a proposal is poor or a
different solver stops sooner. The script checks cost and price
magnitudes and the number of terms before using 64-bit sums.
The final divisions by scored rows and by scored dates use exact
fractions. A rerun giving a smaller but still positive certified
bound verifies the same sign. The [pinned run](components.txt)
states the specific number above.

## Diagnostics

* [Small exhaustive tests](test_quota.py) check every permissible
  assignment in each of 24 artificial tables. Separate tests of
  the [projection bounds](joint_projection.txt) compare them with
  direct enumeration on 240 examples.
* [A further restriction](balance.py) also prices the requirement
  that training sums add to the observed type totals. Its extra
  name absorbs all non-scoring or absent names together. A vertex
  contributes $(u/B,t)$ in training sums in the units of step 2.
  Affine price terms preserve the piecewise concavity. We evaluate
  these terms as fractions and round down the total. This extra
  restriction is unnecessary for the positive S19A certificate.
* The [date-only proof](date-proof.md) drops type quotas entirely.
  It establishes a positive slope even for the assignments with
  negative gain. The held denominators then depend on the assignment,
  so step 2 above would be invalid.
