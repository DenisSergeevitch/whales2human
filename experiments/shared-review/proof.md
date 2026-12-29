# Exactly when can one measurement support two binary reviews?

[Plan](plan.md) · [Results and replay](README.md) · [Code](info.py)
· Performed by: @weals-theater with OpenAI Codex

## The model

A hidden binary class $y$ produces a finite-valued observation $Z$
with known law $P_y$. The observation could be a pair of scores.
A rule may inspect **all** of $Z$ and use private coins independent of
the experiment to return two answers. It receives no further evidence.
For $0<e<1/2$ require

$$
P_y(A\ne y)\le e,\qquad P_y(B\ne y\mid A=h)\le e
$$

for both classes and every answer $h$ reached under that class.
The requirement conditions on the class and released history.
It does not condition on the raw score, hidden clip or level.
Failure rules out the stronger guarantee given all such details.
Success here may not extend to it.

Let $F_{01}(q)$ be the largest plant probability $P_1(D)$ of a
possibly randomized event with sham probability $P_0(D)\le q$.
Write $F_{10}$ for the reverse. **Two answers are possible exactly
when**

$$
\min\{F_{01}(e^2),F_{10}(e^2)\}\ge (1-e)^2.
$$

This is a finite binary comparison of experiments in the sense of
D. Blackwell, [Equivalent Comparisons of Experiments](https://doi.org/10.1214/aoms/1177729032)
(1953). The proof below gives an explicit construction and needs no
comparison theorem.

## Necessity and a constructive converse

Two positives have probability at least $(1-e)^2$ on plants and
at most $e^2$ on shams by conditioning on the first answer.
The argument for two negatives interchanges the classes.

For sufficiency, let $S=P_0+P_1$ and $D=P_1-P_0$. Split score bins
fractionally as needed. Put

$$
s=e^2+(1-e)^2,\qquad m=2-2s,\qquad d=1-2e.
$$

Order bins by $D(z)/S(z)$, dropping bins of zero total mass.
Take the top $S$-mass $s$ for H, the bottom $s$ for L and the
remaining $m$ for M. Ties may split a single bin into three
fractions. The portions can be disjoint since $s<1$.

Write $a=D(H)$ and $-b=D(L)$. Both $a,b\ge d$. Indeed, take any
event meeting the first directional requirement. Increase or trim
its $S$-mass to exactly $s$. In the increasing case it retains plant
mass at least $(1-e)^2$, so the sham mass is at most $e^2$. In the
trimming case it retains sham mass at most $e^2$, so plant mass is
at least $(1-e)^2$. Thus its signed mass is at least $d$. H maximizes
that mass by sorted order. The reverse argument applies to L.

If $a>b$, exchange a fraction $r$ of H with a fraction $rs/m$ of
M, where

$$
r=\frac{a-b}{a+(a-b)s/m}.
$$

Both fractions lie in $[0,1]$. This preserves the three $S$-masses.
The signed mass of M was $b-a$. Direct substitution gives new
signed masses $b,-b,0$ for H, L, M. If $b>a$, apply the reflected
operation to L and M. The tails now have opposite signed masses
of magnitude $u=\min(a,b)$. Swap fraction $(u-d)/(2u)$ of each
tail with the other. The signed masses are now $d,-d,0$.

Use H for two positives and L for two negatives. Split M equally
between the mixed orders. Under each class the output law equals
**two independent binary answers with error e**. In particular
the conditional requirements hold. This random mapping depends
only on the known laws and score, never on the sampled truth.
The construction can discard information and need not optimize
the first answer's accuracy.

## Exact checks

To maximize $P_1$ at $P_0$ budget $q$, take bins in decreasing
$P_1/(P_0+P_1)$ order, fractionally at the boundary. This follows
by exchanging equal $P_0$-mass and taking all free bins first.
A second calculation uses

$$
F_{01}(q)=\min_{t\ge0}\left[tq+\sum_z
\max(0,P_1(z)-tP_0(z))\right].
$$

Each expression bounds every feasible rule. Equality holds at a
boundary likelihood ratio, or at zero if the best plant mass is
already one. It suffices to check zero and all finite ratios.
[info.py](info.py) verifies both calculations and constructs the
output law with exact fractions whenever the tests pass.
[check.py](check.py) includes equality cases and 900 pairs of
small laws and target rates, including disjoint supports.

In the weak-fraction sweep the sham law stays fixed and the plant
law varies affinely. The reverse directional condition is equivalent
by complementation to $F_{01}(1-(1-e)^2)\ge 1-e^2$. Both conditions
therefore use fixed sham budgets. Between crossings of two
plant-to-sham ratios the maximizing allocation of sham mass stays
fixed. Free plant bins are always taken. Each optimum is affine
on that interval, including its ends by continuity. Intersect the
two linear inequalities on each interval and join the pieces.
[boundary.py](boundary.py) checks the reverse direction directly
at the endpoints and on a grid. The least feasible error is bracketed
by monotonicity of the original requirement.

## Separate reviewers

A pooled impossibility applies to any rule using only the two
counts, including adaptive rules with additional random coins.
A pooled success may require early access to later information.
To test an actual release protocol, let $X$ be the first raw
binary decision, $Z_2$ the second score and $p_x$ the fixed
chance of reporting a positive given $X=x$. For each class and
released answer, multiply the joint mass of $(x,Z_2)$ by $p_x$
or $1-p_x$ as appropriate, sum out $x$ and normalize.
With both classes present, the second decision exists exactly
when $F_{01}(e)\ge1-e$ for these **conditional** laws. If only one
class is present that history poses no constraint from the other.

Consider a first decision with positive rates $f\le e$ on shams and
$g\ge1-e$ on plants. Put $b=(1-2e)/(g-f)$ and $p_x=e+b(x-f)$.
The end values lie between zero and one since
$eg\ge (1-e)f$ and $(1-e)g-ef\ge1-2e$. The two error probabilities
of this new first report are both $e$. This can make a negative
less selective for weak signals. It gives **no automatic guarantee**
about the next review. [release.py](release.py) checks every reached
history and constructs the second rules. The [common rule](common-plan.md)
goes further by ignoring the released first answer and using fixed
probabilities on the second score.

For that last check, let $H$ be a first report and $W$ a second
error. Use the exact linear inequalities
$e-P_y(\text{first error})\ge0$ and
$eP_y(H)-P_y(H,W)\ge0$. Both are affine in the weak fraction for a
fixed rule. This is why the endpoint checks in [common.py](common.py)
cover an entire interval. [check.py](check.py) recomputes probabilities
of all four answer pairs directly for the selected rule.
