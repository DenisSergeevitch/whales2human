# A lower bound on time for a reply at one receiver

[T-4400](../../theories/current/before-reply.md) · [measurement rules](rules.md) · [calculations and checks](README.md)

The clock starts with a **particular pulse** from A. B is the source of a particular later arrival. X is a stationary receiver. Imagine the most permissive reaction, with zero processing time. If the sound still could not have reached B, that pulse of A cannot explain that emission of B. Passing this necessary condition would establish no response.

## 1. A travel budget

Let $T(P,Q)$ be the shortest acoustic time between positions. Assume a static isotropic medium with speed $u=1450\le c(z)\le v=1550$ m/s depending only on depth. The straight and deformed paths used below must stay in water. No obstacles, currents, moving surface or horizontal gradients are modelled. Write $m=u/v=29/31$.

A and B denote the positions at emission. The direct A arrival at X must be a fastest one. If B heard A, append B's movement from reception to its own emission to the acoustic route. Movement slower than $u$ cannot beat sound on this leg. Allow a further $e=20$ m for the ear and emission point. Thus the difference of emission times must be at least $T(A,B)-e/u$. Let $\Delta_+$ upper-bound the difference of arrival times at X. A necessary condition is

$$
u\Delta_+ + e \ \ge\ U + m b - s,\qquad
U=uT(A,B),\quad b=|BX|,\quad s=uT(A,X).
$$

Here $T(B,X)\ge b/v$. A late copy of B lengthens the measured interval. A late copy of A shortens it. A possible unmeasured delay of A must be added to $\Delta_+$. Arbitrary delay defeats the test.

## 2. A range bound from earlier reflections

Let X be at depth $H\ge H_0>0$. The sources are above X and below the surface. Direct and image rays used for measuring angles must be regular, with fixed horizontal azimuth and no horizontal reversal. A surface return is specular at a flat interface. For elevation $\alpha$ from horizontal, Snell's invariant is $\cos(\alpha)/c$. Along a ray the speed is at least $m$ times that at X. An upper bound $\bar\alpha$ on absolute elevation at X therefore gives an upper bound on absolute slope along the ray,

$$
p(\bar\alpha)=\sqrt{(m\cos\bar\alpha)^{-2}-1}.
$$

Vertical turning does not invalidate this bound on total vertical excursion. For a source at horizontal range $R_i$ and height $h_i$ above X, $h_i\le p_i R_i$ and $2H-h_i\le p'_i R_i$ for a direct arrival and its reflection. Add them to get $H\le j_iR_i$ with $j_i=(p_i+p'_i)/2$. The candidate finder uses a nominal image lag. The bound uses the angle limits.

**Transfer to B.** Suppose this earlier pair belongs to B. Both direct arrivals are fastest, with their true arrival gap at X bounded in absolute value by $G$. The two emission positions are at most $V$ times their absolute emission interval plus $e_0$ apart. The scenarios use $V=20$ m/s and $e_0=20$ m. This offset is for two B emissions. The earlier $e$ describes an ear and an emitter at the tested response.

If the displacement is $D_*$, the triangle inequality and available straight chords give $|T(B_i,X)-T(B,X)|\le D_*/u$. Hence $D_*\le V(G+D_*/u)+e_0$. With $V<u$,

$$
D_*\le D=\frac{VG+e_0}{1-V/u},\qquad
R\ge R_i-D\ge H(1/j_i-D/H_0).
$$

A nonpositive factor supplies no positive floor. Otherwise set $j=1/(1/j_i-D/H_0)$ so $H\le jR$. This step uses **no echo of the target**. The separate same-pulse comparison simply takes $j=j_i$ for B's current pair.

**Delayed B variant.** Suppose the early direct is a first arrival well before A. Under the reply hypothesis even the fastest B arrival cannot precede A at X by more than $e/u$, by the triangle inequality. It must therefore follow the earlier direct, yet occur no later than the registered B arrival. Their measured interval plus error still supplies an upper bound $G$. Keep B's horizontal azimuth but drop its elevation constraint. This requires its registered path to preserve azimuth, and requires the earlier mark to precede the earliest possible response. Both hold as explicit assumptions in this variant. In the combined stress the last anchor ends at least 1 s before the reference, leaving room even after the 250 ms shift, clock errors and body allowance.

## 3. Remove the unknown caller distance

Write $x,R$ for horizontal ranges of A,B and $a,h$ for their heights above X. Let $\phi$ be the horizontal separation at X, $k\le-\cos\phi$. Then their horizontal distance $L$ satisfies $L^2\ge x^2+R^2+2kxR$. Use $h\le\eta R$ where $\eta=\min(j,p_B)$, or $\eta=j$ for delayed B. Also $a\le H$ and $a\le p_A x$. By the straight chord,

$$
s\le \sqrt{x^2+a^2}\le x+ER,\qquad E=j\min(1,p_A/2).
$$

Indeed, for $x>0$ the excess is bounded by both $a$ and $a^2/(2x)$. At zero, the slope constraint forces $a=0$.

Choose $0\le w\le1$ with $k+w\ge0$. We want a lower bound on $(U+mb-s)/R$.

**Near.** If $x\le wR$, use $L\ge R+kx$, $U\ge mL$, $b\ge R$ and the upper bound on $s$. This gives $K_1=2m-E-w(1-mk)$.

**Far.** If $x\ge wR$, place $X'$ at B's depth, a horizontal distance $wR$ from X towards A. Then $d=|X'X|=\sqrt{w^2R^2+h^2}$. Contract each A-to-B path about A horizontally by $\lambda=(x-wR)/L$, then rotate it to end at $X'$, keeping every depth. This is a contraction because

$$
L^2-(x-wR)^2 \ \ge\ R^2(1+w^2+2kw)+2(k+w)R(x-wR)\ \ge\ 0 .
$$

If $L=0$ then $x=wR$ and we may take $\lambda=0$. A path element with horizontal length $d\ell$ and vertical component $dz$ has duration equal to the norm of the two-vector

$$
\left(\frac{\sqrt{\lambda^2d\ell^2+dz^2}}{c(z)},\ \frac{\sqrt{1-\lambda^2}\,d\ell}{c(z)}\right).
$$

The integral of the first component bounds $T(A,X')$ from above. The integral of the second is at least $\sqrt{1-\lambda^2}\,L/v$. By the triangle inequality for the integral and taking the infimum over paths,

$$
U^2\ge (uT(A,X'))^2 + m^2\big[L^2-(x-wR)^2\big].
$$

Set $y=\max(s-d,0)$. Then $y\le uT(A,X')$ and $y\le x-wR+ER$. Comparing squares shows $U\ge y+gR$ whenever $0\le g\le m^2(k+w)$ and $g^2+2Eg\le m^2(1+w^2+2kw)$. Take

$$
g=\min\{m^2(k+w),\ \sqrt{E^2+m^2(1+w^2+2kw)}-E\}.
$$

Since $m\sqrt{1+r^2}-\sqrt{w^2+r^2}$ is nonincreasing for $r\ge0$, substitute $\eta$ for $h/R$ in the difference of slant lengths. Thus $K_2=g+m\sqrt{1+\eta^2}-\sqrt{w^2+\eta^2}$ works in the far case.

**Conclusion.** Each admissible $w$ gives $K=\min(K_1,K_2)$. If $K>0$ a reply requires

$$
\boxed{\ \Delta_+\ \ge\ (K H_0/j-e)/u\ } .
$$

We may maximize over a fixed grid since all inequalities hold simultaneously. A coarse grid only loses power. For $k\le-m$ even $K_2\le m^2(k+w)+m-w\le m+k\le0$. When guaranteed horizontal separation is at most about 20.69° the method cannot exclude a reply.

## 4. Wrong associations and the limits of the proof

Put all measured time floors in increasing order. Use zero for an uninformative floor in this positive-gap test. If at least $q$ of $n$ anchors are correct then the $q$-th smallest floor is necessary. Otherwise more than $n-q$ entries contradict the reply, and all those entries would have to be wrong. This counts errors with multiplicity and needs no independence. With $q=1$ even the weakest entry must exclude. If every pair belongs to a different source, nothing follows. The [position test](witness-plan.md) explicitly constructs this failure.

[Bounds](bounds.py) encloses trigonometric values using Machin's identity and alternating series on $[0,\pi/4]$. The absolute elevation cap is expanded by the angular error. The azimuth penalty is the half-width of a spherical cap at elevation $\alpha$, $\arcsin(\sin\epsilon/\cos\alpha)$, rounded up. Abstain if the cap reaches a pole. Use integer square roots at scale $10^9$. Floating-point arithmetic may propose $w$ for the transfer, but only its outward-checked rational bound is used. The input waveform measurements themselves are numerical.

[Lean](lean/) checks **eight rational implications**. In [SweepGuard](lean/SweepGuard.lean) use $W=wR$, loss $ER$, $p=mk$, $G=gR$, $z=uT(A,X')$, lower linear term $m^2(k+w)R$ and intercept $m^2(1+w^2+2kw)R^2$. $P,Q$ are the slants at height $\eta R$. The formal $K$ there is in metres, i.e. the coefficient above times $R$. [TransferGuard](lean/TransferGuard.lean) checks the clock order, displacement, range transfer and error count. The statements have explicit premises and separate type witnesses. The real-valued argument above, physical model, Snell law, all ray and source assignments, and signal processing lie outside these formal checks. No claim of a verified animal response follows.
