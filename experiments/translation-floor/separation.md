# Can an arbitrary, unknown direction of the tag-to-source vector rescue 3.20 m?

Follow-up after [the first trajectory search](first.md). This derivation describes the initial six instants in candidate.json. The second certificate tight.json adds an instant at +1.069 s, with nonzero weight on the B speed bound there. The added node has zero weight on both spacing bounds. Use six motion intervals instead of five, 28 vectors instead of 24. All steps below apply to either list. No positions, velocities, spline model, planar motion, horizontal source direction or choice of closest approach from that search are imposed on the unknown animals. We use only four linked marks and **two instants** at which the receiver separation has to be at least four metres. The instants were chosen using numerical proposals. They are ordinary points in the interior of the required interval.

A numerical search suggests a strict contradiction for every constant displacement of norm at most 3.20 m. Before accepting it, reconstruct the four marks from the original records, use the fixed affine clocks without rounding, check all inequalities below with rational numbers and check the final matrix by an exact positive-definiteness test. A nonzero numerical residual, a solver status, or a gap based only on relaxed simultaneous motion is insufficient.

## Variables and times

Work in seconds and metres. For a linked pair write $a$ for the **earliest** allowed tag A arrival and $b$ for the **latest** on B, using half a millisecond in the respective local clocks. Take the nominal tag A time of pair 139 as origin. Let $c=1500$, $V=5$, $R$ be the proposed upper radius, $q=R/c$ and $X=B-A$. At every time the credited source is $S=A+d$ with the same unknown vector $d$ and $|d|\le R$. Acceleration norms of the two tags are at most 2. Thus either position differs from its first order extrapolation by at most $h^2$ over time $h$. Neither tag can travel faster than V. These bounds hold throughout the short intervals used below, well inside the span of the depth observations.

For the free pair 139 (2186/2473), $a>b$. If the two times belong to one direct emission, the reverse triangle inequality implies

$$|B(b)-A(a)|\ge c(a-b).$$

Indeed if A arrived $s$ later and B arrived $t$ earlier than the specified endpoints, the required distance grows by $c(s+t)$ and shifting the receivers back to those endpoints can lose at most $V(s+t)$. At the midpoint $T=(a+b)/2$ this gives, with $U=A'$ and $W=B'$ evaluated there,

$$|X(T)+(b-a)(U+W)/2|\ge c(a-b)-(b-a)^2/2=L.$$

The right side is positive. Its square is a **lower** bound on the squared norm used as the objective.

## Three credited upper bounds

Use pairs 135, 138 and 140. Each has the A credit. Use its own time $T=a-q$ and $h=b-T$. Put $U=A'(T)$, $W=B'(T)$. The A range from $S(T)$ at time $a$ is at most

$$|d-qU|+q^2\le R-d\cdot U/c+E,\qquad E=V^2 R/(2c^2)+q^2.$$

The square-root tangent at $R^2$ gives the inequality even for $|d|<R$. Let the true emission time be $T+z$. Its A arrival is at or after $a$. By the triangle inequality and subsonic speeds,

$$-cz-V|z|\le p,\qquad p=-d\cdot U/c+E.$$

For an arrival at $a+s$, $s\ge0$, one can keep the extra nonnegative term $(c-V)s$ on the left. The B arrival is at or before $b$, so

$$|B(b)-S(T)|\le ch-cz+V|z|.$$

Both $-cz\pm V|z|$ decrease with $z$. Consequently the largest possible $-cz+V|z|$ under the first inequality occurs when $-cz-V|z|=p$. At that endpoint $|z|\le |p|/(c-V)$. This bounds the maximum by $p+2V(Vq+E)/(c-V)$. We **do not** need to bound the actual emission away from substantially later times when $|d|$ is small.

Use $E+2V(Vq+E)/(c-V)+h^2\le\epsilon$ with $\epsilon=0.000130$ m, checked per pair. Taylor expansion at B then gives, for $M=ch+\epsilon$,

$$|X(T)+hW-d|\le M-d\cdot U/c.$$

Check $M>Vq$, square and use $|d\cdot U|\le RV$ to get a necessary quadratic constraint

$$|X(T)+hW-d|^2+2M(d\cdot U)/c\le M^2+(Vq)^2.$$

This accounts for motion during travel to both tags. Treating the receivers as stationary at a simultaneous nominal time would lose information on the scale of the gap being tested.

## Motion between instants

Order the four resulting times, the two selected separation instants and, for the seven-node calculation, the additional speed check. For either tag and each consecutive interval of duration $H$, let $r(s)$ be half its acceleration at fractional time $s\in[0,1]$. Thus $|r|\le1$. Use the actual vector moments $m=\int r(s)\,ds$ and $n=\int (1-2s)r(s)\,ds$. For that tag the exact change in velocity is $2Hm$ and the displacement is $H$ times the initial velocity plus $H^2(m+n)$. Subtract the A displacement from B to update $X$. This includes arbitrary changes of direction between nodes.

For any strictly positive step function $w$ let $f=(1,1-2s)^T$ and

$$K=(\int w)\int ff^T/w.$$

Then the sum over spatial components of $(m_j,n_j) K^{-1}(m_j,n_j)^T$ is at most one. To see it, project $\sqrt{w}\,r_j$ onto the two functions $f_i/\sqrt{w}$ in the space of square integrable functions. The squared projection norm cannot exceed the original squared norm. Add over $j$ and divide by $\int w$. The verifier integrates the quadratic polynomial on each constant bin exactly. Distinct choices of $w$ give simultaneous inequalities on the same true moments. No stepwise-constant motion assumption is made.

## Certificate form

Use vectors for $X$ at the first instant, $d$, both initial velocities, and four vector moments per subsequent interval (two per tag). These give 24 unknown vectors for the six-instant calculation. We only need a weighted sum of necessary quadratic inequalities in these vectors. Norms squared and dot products are represented by symmetric matrices. Add $|d|^2\le R^2$, $|X|^2\le400$, speed limits, two lower spacings as $-|X|^2\le-16$, and the three credited upper bounds.

Take nonnegative rational multiples of the inequalities. If their matrix sum **minus** the objective matrix is positive semidefinite, the objective is at most the sum of the weighted right sides. This argument applies separately to every spatial coordinate, then sums over those coordinates. A weighted right side strictly less than $L^2$ is impossible. A certificate can use many rational weights chosen by a floating-point search. Its validity is independent of that search. This implication also covers all directions of d, any allowed number of turns of the receivers and smaller positive displacement lengths.
## Why the lower endpoint is open

For the seven-instant certificate at R = 3.201700 m, freeze the rational multipliers, weight functions and three additional times. Vary only R in the formulas above. The ordering and interior of the instants, the bound on the Taylor remainder (strictly below ε in the verifier), and M > Vq all have strict slack. The coefficient matrices and right sides depend continuously on R in that neighbourhood. All 28 leading principal minors are strictly positive and the upper bound is strictly less than the required square. Finitely many strict inequalities therefore persist for some positive increase in R. This excludes even an infimum equal to 3.201700 m. No claim that the infimum is attained is needed.
