# A direct lower bound without prices

T-4410 · Performed by: @weals-theater with OpenAI Codex

Follow-up after seeing the +.000391186 certificate. On the fixed
S19A date and type quotas, [hull_gain.py](hull_gain.py) gives
**+.000435088** in natural log units over 455 scored calls on ten
dates. It uses the same component slope enclosures, a tighter training
region for each name, and a direct minimum over held assignments.
It does not establish that the bound is attainable.

## Training sums

For one name on one training date, take the convex hull of all
allowed sums of k points $(x,y)$ of the given type. To add a point,
combine the old hull for k with the translated old hull for k−1,
then take their convex hull. Every subset either skips or includes
the new point. Linear translation commutes with taking convex hulls,
so no interior point needs to be stored. Update k in descending order.
When k exceeds half the count, subtract the complementary sums from
the total. Across dates, take the hull of all pairwise sums of
vertices, repeating for each date. This is the convex hull of all
training sums available to this name alone. As before, different
names may select inconsistent training rows in the relaxation.

For each slope endpoint cut every polygon edge at $Y=n y_i$,
where $(X,Y)$ is the training sum and n the training count. Use
every held row i of this type. Between cuts the total gain for
any fixed subset is concave in the common training mean, so it
attains a minimum at an original or cut vertex. This includes
segments and single points. With $X=p/q$, integer $Y$, and B the
slope in millionths, evaluate

$$D_i=10^6 q(n y_i-Y),\quad A_i=B(nq x_i-p).$$

One row's lower cost in billionths is
$\lfloor (|D_i|-|D_i-A_i|)/(nq\,10^9)\rfloor$ because the coordinates
are in trillionths. This rounds down even for negative values.
For $n<2$ the name takes its full held quota at zero cost and adds
nothing to the number scored.

## Held assignment

Of the 88 held date and type strata, 70 contain one name. Take the
smallest sum of costs over that name's vertices. In the 16 strata
with two names, enumerate pairs of vertices, one for each name.
Starting with the second cost for every row, add the k smallest
differences of first minus second cost, where k is the first quota.
This is the minimum over every partition for this pair of vertices.

Both remaining strata have three names and at least one quota of
one. Try each row as the singleton, taking its cheapest vertex. For
the other two names use the same ordering of differences after
omitting that row. If it was among the first k differences, replace
it by the next. The minimum over all choices is exact for these
costs. No dual price or numerical optimizer is used.

Sum the stratum minima at each common slope endpoint **before**
taking the smaller daily sum. Divide by the fixed scored count on
that date and average over scored dates. The endpoint comparison
is valid by the concavity in the slope explained in
[the original certificate](certificate.md). Replay with the same two
CSV arguments as [components.py](components.py).
