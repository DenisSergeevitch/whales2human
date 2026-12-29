# When can two positions fit?

28 December 2026 · T-4555 · Performed by: @weals-theater with OpenAI Codex

Let X contain n increasing recorded times, Y contain n−1, in ms.
Deleting position k of X leaves a proposed ordered correspondence.
For each pair of retained indices let u,w be positive separations
in X,Y. All tests below concern the retained marks only. A missing
counterpart in Y and an extra mark in X give exactly the same input
to the tests.

## Fitting a proposed position

Take σ ≥ 0 as the allowance on **each** recorded arrival. Put

$$
\kappa=\frac{2cv}{c^2+v^2},\quad
L=\frac{1-\kappa}{1+\kappa},\quad H=1/L,
\quad c=1500,\quad v=4.5.
$$

For fixed b in [L,H] require an intercept a such that each matched
point lies within $(1+b)\sigma$ of $y=a+b x$ vertically. The
allowance comes from one error on y and another scaled by b on x.
These intervals in a overlap exactly when

$$
|w-bu|\le 2\sigma(1+b)
$$

for every pair. At b=1 this says the range of the observed lags is
at most $4\sigma$. For one unknown rate, intersect [L,H] with
the lower bounds $(w-2\sigma)/(u+2\sigma)$ and all upper bounds
$(w+2\sigma)/(u-2\sigma)$ with $u>2\sigma$. This is a test on the
observed order. It imposes no acceleration or geographic constraint.

Allow the rate bound to hold separately for every pair. The
lower and upper limits are now

$$
L u-2\sigma(1+L)\le w\le H u+2\sigma(1+H).
$$

Equivalently $|w-u|\le\kappa(w+u)+4\sigma$, the moving-source
test of [#4516](https://github.com/DenisSergeevitch/whales2human/pull/4516).
Thus a shift fit implies an affine fit, which implies this motion
fit. The latter is conditional on the propagation model in #4516.
It allows free time origins, unrestricted range and two receivers
each moving at up to v, like the source. It does not impose a common
trajectory across codas. The smallest admissible σ is the positive
part of the largest pairwise excess $(|w-u|-\kappa(w+u))/4$.
[The independent check](verify.py) obtains this maximum by tracking
the largest rises of $(1-\kappa)y-(1+\kappa)x$ and
$(1-\kappa)x-(1+\kappa)y$ above their respective past minima.

## Sharp interior guarantees

Assume the first and last positions match. Let g be the minimum
spacing in X. For shifts alone, **g > 8σ** guarantees at most
one admissible position. For one unknown affine rate, the sharp
sufficient condition is

$$
g>4\sigma(1+1/L)=8\sigma/(1-\kappa).
$$

To prove both statements take hypothetical fits deleting p and q,
where p < q are internal. The first assigns some y to $x_{p+1}$
and the second assigns it to $x_p$. Write their lines as f,h
with slopes b,d. Put $A=\sigma(2+b+d)$. At the two shared end
points $|f-h|\le A$, and hence everywhere between by linearity.
Also $|f(x_{p+1})-h(x_p)|\le A$.

Writing $G=x_{p+1}-x_p$, this gives $bG\le 2A$. If $d\le b$,
then $2A\le4\sigma(1+b)$. If $d>b$, use the right endpoint T.
There $f(T)-h(T)\ge-A$ and therefore

$$
bG \le 2A-(d-b)(T-x_p)
    =4\sigma(1+b)+(d-b)(2\sigma-T+x_p).
$$

If $T-x_p<2\sigma$, g itself is already below the claimed bound.
Otherwise again $g\le G\le4\sigma(1+1/b)$. Finish with $b\ge L$,
or with both slopes set to 1 for the shift test.

For any positive σ take X at $0,g,2g,3g$ and Y at
$0,1.5bg,3bg$, with $g=4\sigma(1+1/b)$. With either internal
position removed the range of $y-bx$ is exactly $bg/2$.
Both possibilities fit. Use $b=L$ for the affine threshold and
$b=1$ for the shift threshold. Equality cannot be included.

These claims guarantee at most one feasible position. A completely
wrong partner could still pass. Even the right pair may give no fit.

## Motion needs information about adjacent gaps

Suppose two distinct interior positions p < q could be deleted.
The two proposed matches at the first disagreement have identical
predecessors. If the gap just before $x_p$ is h, the same w
must work with both $u=h$ and $u=h+G$. The upper limit for h
must reach the lower limit for h+G. Multiplication gives

$$
(1-\kappa)^2 G\le 4\kappa h+8\sigma .
$$

Failure of that inequality at every possible p rules out
ambiguity based on X alone. With n listed times and zero-based
positions, p ranges from 1 to n−3. In the [stress check](stress.txt)
all 730 directions meet this sufficient condition at 0.5 ms.

A minimum spacing alone can never guarantee uniqueness here.
For any g > 0, even with σ=0, choose X at $0,100g,101g,201g$
and Y at $0,100.5g,201g$. Either interior deletion fits since
$.5\le200.5\kappa$. Restricting the range of gap lengths matters.
If the **ends** are candidates, a regular train missing its first
or its last mark also admits both possibilities under a pure shift.

## Why a unique position leaves the cause open

Even with no errors in time, X at 0, 40, 130, 190 ms and Y at
0, 130, 190 ms have one admissible position under all three tests.
One history has four pulses with the second missed in Y. Another
has three pulses and a false annotation at 40 ms in X. Times alone
cannot choose between them. A call boundary cutting off an end
is another explanation when the unmatched mark is first or last.
Adding an unobserved pulse to both histories can leave both lists
unchanged. These are within-coda statements. They do not classify
caller changes between codas.

At σ=1.25 ms a 5 ms lag span fits a shift. If a full alignment
already meets that span by rank, removing a matched pair cannot
increase it. The minimum 15 ms gap also exceeds the 10 ms
uniqueness threshold. In that case a perfect internal recovery
at this allowance is forced by selection. At smaller allowances
the order guarantee can persist while the true location fails
the timing check.
