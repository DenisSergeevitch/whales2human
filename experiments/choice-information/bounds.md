# A power ceiling for the binary form channel

[Question and results](study.md) · [Assumptions](plan.md) ·
[Integer substitutions](Witness.lean) · [Algebra](Choice.lean)

## What is being bounded?

Let \(P,Q\) denote two laws for an entire observation history. A test
rejects with probability in \([0,1]\). Its size is the probability of
rejection under \(P\), and power is that probability under \(Q\).
Throughout this page the test **knows** the two laws. We maximize power
over the pair and the test together, with size at most \(\alpha=1/20\).
The number \(n\) bounds the number of informative answers on every path.
The [blind-audit problem](followup.md) instead requires a single test to
work for a family of possible observation laws.

For the proposed three-outcome score let both models give the same
probability \(s\) of a start, and let \(p,q\) be their probabilities
of five clicks given a start. The ratio of the probabilities assigned
to a five is \(sq/(sp)=q/p\), for another form it is \((1-q)/(1-p)\),
and for an observed no-start it is 1. The log of each ratio is the
paired improvement. A common forecast of starts does not guarantee that
the actual two laws agree on all other observations. For our power
experiment, agreement on those conditional laws is an **assumption**.

## First benchmark, known balanced risks

Reverse the bit when the known direction favors the other form.
Let the resulting matches be independent with probabilities \(1/2\)
and \(1/2+d\). The likelihood ratio is increasing in the count of
matches \(K\). Reject above \(k\), and at \(k\) reject with probability

\[
 \rho=(\alpha-P(K>k))/P(K=k).
\]

Choose \(k\) so that \(0\le\rho\le 1\). This gives maximum power
\(Q(K>k)+\rho Q(K=k)\) by the likelihood-ratio test. [power.py](power.py)
sums integer masses and searches the first passing integer. Power is
nondecreasing since one can ignore an extra trial. At \(d=1/20\) the
last failure is 616 with power .7999337631 and the first success is
617 with .8001255000. [Witness.balanced](Witness.lean) checks both
critical counts and the exact integer comparisons. This is a
conditional benchmark. The observer neither chooses the right forecast
from examples nor has to estimate a direction.

## Second benchmark, history-dependent risks

Bound the conditional odds change at **each identical past** by
\(G=11/9\) or its reciprocal. All other observation transitions
have the same conditional laws. Conditional risks may change with the
history, including past answers. At a nontrivial step orient the bit so
that \(0<p\le q<1\). Then \(q(1-p)\le Gp(1-q)\). Degenerate moves
with identical outcomes supply no new information. Common seeds may
randomize the design and test. Let

\[
 V_n(t)=\sup_{(s,b)}(b-ts),\qquad t>0
\]

for the attainable size-power pairs at depth at most \(n\).
This function is convex, nonincreasing, lies in \([0,1]\), and
\(V_0(t)=\max(1-t,0)\). At a split put
\(a=tp/q,\ b=t(1-p)/(1-q)\). The alternative weights \(q,1-q\)
give mean \(t\), and \(a\le t\le b\le Ga\). The two continuation
values thus combine into the height at \(t\) of the chord with
endpoints \(a,b\). Extending the right endpoint to \(Ga\) only
raises a chord of a convex function. Conversely, for any \(x\) with
\(x\le t\le Gx\), use \(q=(G-t/x)/(G-1),\ p=qx/t\).
Both laws are valid and the odds ratio is \(G\) for an interior chord.
Both continuations can be chosen separately. The two endpoint choices
skip a step. Hence

\[
 V_{n+1}(t)=\max_{t/G\le x\le t} C_x(t),\qquad
 C_x(t)=\frac{(G-t/x)V_n(x)+(t/x-1)V_n(Gx)}{G-1}.
\]

This recursion also appears in a different setting in
[Dong, Durfee and Rogers, Theorem 3](https://proceedings.mlr.press/v119/dong20a/dong20a.pdf#page=5)
after taking the logarithm of the price. The earlier repository
checks [#944](../tempo-rounding.md), [#1040](../recurrence-power.md)
and [#1676](../rhythm-evidence-power.md) use related testing envelopes.

Any price gives \(\mathrm{power}\le V_n(t)+\alpha t\).
With the observed mixing seed the attainable set is convex. For
finite depth it is compact by induction using the closed odds
inequalities, products of compact sets and convex hulls in the plane.
The nondecreasing upper power frontier is concave and has a supporting
slope \(t\ge0\) at the interior size \(\alpha\). Thus minimizing this
upper bound gives the best power. Only the **upper** inequality and
a feasible ordinary binomial test are needed for the integer threshold.

## Two routes to 613 versus 614

**An outer check without a grid smoothness argument.** On a rational
grid of ratio \(r=1+1/s\), take the least \(k\) with \(r^k\ge G\).
Any admissible chord is contained in a chord spanning \(k+1\) grid
steps. Bounding the value by the enclosing chord uses convexity.
Round the left weight up, since the true function is decreasing.
Beyond the grid the trivial upper bound is 1. The fixed-point program
[adaptive.py](adaptive.py) and [chord.cpp](chord.cpp) check this
coarser bound. The first grid with \(s=360\) did not exclude 80% at
596. With \(s=768\) it does. We retain this simple check separately.

**Bounding the loss between grid choices.** Now let \(r^k=G\) exactly
and \(h=r-1\). Consider a moving chord with left endpoint
\(a=x(1+uh)\) between grid neighbors \(x,rx\), \(0\le u\le1\).
At a grid price, both neighboring chords are feasible. Write
\(A(x)=[Gf(x)-f(Gx)]/(G-1)\) for the intercept of the chord of
\(f=V_n\). Convexity bounds \(f(a)\) and \(f(Ga)\) by their linear
interpolants. With \(\ell=ur/(1+uh)\), substitution gives

\[
 C_a(t)\le(1-\ell)C_x(t)+\ell C_{rx}(t)
          +(\ell-u)[A(x)-A(rx)] .
\]

The coefficient of \(t\) agrees exactly, and
\(0\le\ell-u=u(1-u)h/(1+uh)\le h/4\).
This algebra holds for interpolating arbitrary stored endpoint values
when the left side uses the linear interpolants. Only the true function
needs to be convex. This is the key identity checked in `Choice.chordCap`.

For a uniform bound, \(f(x)-f(rx)\le h\). Indeed, the size \(s\)
attaining the support at \(x\) satisfies \(sx\le1\), and the same
test is available at \(rx\). Monotonicity at \(Gx,Grx\) then gives
\(A(x)-A(rx)\le Gh/(G-1)\). Thus \(Gh^2/[4(G-1)]\) suffices per
step. The original [tight.py](tight.py) grid conservatively spends
**twice** this amount, \(Gh^2/[2(G-1)]\).

### First enclosure

Use \(k=768,\ R=66,\ t_i=r^i,\ |i|\le Rk,\ M=2^{30}\).
Adjacent integers at scale \(2^{50}\) bracket the root using exact
integer powers. Recurrence and reciprocal bounds enclose each price.
Verify that terminal values are rounded down with error at most
\(2/M\) and that the left weights
\((G-r^d)/(G-1)\) of chords from \(i-d\) to \(i-d+k\) are rounded
down with error at most \(2/M\). Products in the native loop have
sum at most \(M^2\). Division rounds down. On either side outside
the grid use lower bounds \(1-G^{-R}\) rounded down and zero.

For computed lower values \(L_i\), the true value lies between \(L_i\)
and

\[
 L_i+G^{-R}(1+t_i)+(2+3n)/M+nGh^2/[2(G-1)] .
\]

To see this, weight errors cost at most \(2/M\) by the unit range,
and flooring costs at most \(1/M\). When comparing the rounded grid
update to the exact one, first change the weights on the exact
decreasing values, or bound the rounded update against the stored
values using their unit range. The affine error passes through exact
chord weights unchanged because the mean of the two prices is \(t_i\).
The outside-grid allowance covers both end conditions at every depth.

For each interval \((t_{i-1},t_i]\) use \(L_i+\alpha t_{i-1}\)
as a lower bound on the size-adjusted value. The first interval starts
at zero. Above price 20 the trivial value 1 suffices for the minimum.
The upper bound uses actual node prices rounded up, or the trivial cap
1 when a high price would be discarded. The resulting enclosures are
[.7997922655, .7999511659] at 613 and [.8003586881, .8005177100]
at 614. [attain.cpp](attain.cpp) separately constructs two finite
policies with rational transition probabilities and randomizes
between them. [attain.py](attain.py) checks every transition and
mixes upward-rounded sizes and downward-rounded powers.

### Independent upper calculation

[upper.py](upper.py) instead uses \(k=192,R=80\), a single test price
\(G^5\) and **upper** values throughout. Root brackets for every
individual weight come from integer powers. Extend the table by 1
on the left and 0 on the right. Carry \(G^{-R}t\) as an affine
allowance for the right boundary where it is at least one. Round
left weights and each update upwards. The running minimum of the
upper array is safe because the true value is decreasing and the
affine allowance increasing.

At each step use the actual largest positive difference of adjacent
intercept numerators \(11H_j-9H_{j+k}\) on the padded table in integer
units. This bounds the error on its interpolants by the identity above.
The sum of these differences over all 613 steps is 432073438 and
the final node \(5k\) has value 712380379 in units of \(1/M\).
The resulting upper bound is

\[
 \frac{712380379}{M}+
 \frac{1122819\cdot432073438}{8M^2}
 +\left(\frac{11}{9}\right)^5
       \left[\frac1{20}+\left(\frac9{11}\right)^{80}\right]
 <0.799879461 .
\]

[Witness.gridCheck](Witness.lean) verifies the root bracket and
the final comparison to .80 **given the two integer outputs**. The
Python loops producing those outputs are checked computationally.

### A feasible independent experiment

Put \(p=472542/10^6,\ q=11p/(9+2p)\) and reject when at least
311 of 614 independent bits are one. This gives odds ratio exactly
11/9. [Witness.realized](Witness.lean) checks both finite binomial
sums in the Lean kernel. Size is .0499988116 and power .8000555232,
rounded. The independent calculation sums the complementary tail.
This witness proves sufficiency without any interpolation or duality.

## Limits

The 614 threshold concerns the most favorable **pair of laws plus its
test**. A single test required to control size under every unrestricted
null would also have to control it under every alternative in this
class. The more constrained audit problem is treated separately.
Changes to conditional timing, feedback through other measurements,
larger odds shifts, more than two possible informative forms, or
unseen responses can all invalidate a transfer of the count bound.
A hard cap is stronger than an expected number of returns.
