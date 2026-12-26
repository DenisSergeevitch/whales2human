# Why can a different duration still produce the same contrast?

An algebraic check added during implementation of [T-3381](https://github.com/DenisSergeevitch/whales2human/pull/3381).
It explains exclusions. It does not change the [registered filter](plan.md),
replace the solver, or use any movement values. The search for identities
was informed by the observed durations and pace estimates.

Write $H[a,b]$ for the vector of overlaps from the plan, shifting
the origin by 3 s. The interval for a coda of duration $d$ can have
any center in $[d-.15,d+.15]$ and any radius in $[.5,1.5]$. A filter
must score **every** allowed pulse on one coda strictly positively
and **every** allowed pulse on the other strictly negatively. Their
order does not matter here. The following equations make that impossible.

## Two different endings differ only by an onset pulse

For example, set the centers to .6 and 1.2 s. Consider

$$
H[-.6,1.8] = H[.6,1.8] + H[-.6,.6].
$$

The first two pulses have legal lengths 2.4 and 1.2 s. The last
pulse is centered at the first-click reference, with legal length
1.2 s. A filter that cancels the last pulse must give the first two
**the same score**. Their centers are .6 s apart, well beyond
the .3 s needed for the simpler shared-center objection.

More generally, choose allowed centers $x,y$ for the shorter and
longer calls and let $t=y-mx$. For $m=1$ or $2$ put $u_k=t+2kx$.
Each short-call interval $[-u_k,u_k+2x]$ is the union, up to boundaries,
of an onset interval $[-u_k,u_k]$ and $[u_k,u_k+2x]$. The latter pieces
join end to end, so

$$
\sum_{k=0}^{m-1} H[-u_k,u_k+2x]
= H[t,t+2mx] + \sum_{k=0}^{m-1} H[-u_k,u_k].
$$

The joined interval has center $y$. Require all the radii
$u_k+x$, $u_k$ and $mx$ to be in $[.5,1.5]$. With onset removed,
the sum of $m$ short-call scores must equal one long-call score.
For durations $i\le j$ the check tries $x=\max(i-.15,.5/m)$ and
$y=\max(j-.15,.5+mx)$, verifies these belong to the allowed sets,
then verifies the identity by adding signed interval endpoint jumps
with exact rational arithmetic.

## Exchanging right endpoints can reproduce a pace pulse

Whenever both new intervals have positive length,

$$
H[a,b]+H[c,d] = H[a,d]+H[c,b].
$$

This follows from the identical lists of starts and ends on both
sides. If the left side combines a short-call pulse with a protected
pace pulse and the right side contains two allowed long-call pulses,
then a short-call score must equal the sum of two long-call scores.
If both left terms are protected pace pulses, the two right terms
must instead sum to zero. In either case opposite strict signs for
the two calls are impossible. The [exact check](identity.py) tests
center and length inequalities after every proposed exchange.

## Scope

These are sufficient obstructions for a **linear** filter on one
pair. They hold before sampling, after any common linear measurement
of the rectangles and in the absence of sensor noise. They require
the stated response class and nuisance cancellation. They do not
rule out non-linear scoring, a narrower independently justified
response class, information beyond these traces or an animal response.
A case without an identity still needs a constructive margin check.

## A positive example with just 15 nonzero integers

There is one pair left. Here is a separate existence proof added after
the planned solve. It does not use the optimized filter to score motion.

For S19A lines 444 and 644 the durations fall in [1.45, 1.46] and
[2.26, 2.27] seconds. The pace predictions are 3 s and between 2.0
and 2.1 s. Make the uncertainty *larger* for this proof. Require each
center relative to the reference to be allowed anywhere in [1.30, 1.61]
or [2.11, 2.42] respectively. Require cancellation at both 2.0 and
2.1 s as well as 3 s for pace. Every intermediate two-second pace
pulse is their piecewise linear interpolation on [2.0, 2.1].

Take the 15 entries of W from [witness.py](witness.py), with all
other weights zero, divided by 144. Their absolute sum becomes one.
The sum and the sum weighted by time vanish, as do the eleven onset
and three pace inner products. The smallest signed gain is at least
17/3600 on the first interval family and 1/1800 on the second.
Both exceed .0001 even after deducting the numerical slack.

To verify this by integers, express the two endpoints in centiseconds.
The window edges are multiples of ten. The sum constraints have even
bounds because the centers in hundredths are integers. The width
bounds are also even. Thus all vertices are integer centiseconds,
including those dividing a sum plus or minus a difference by two.
Enumerate every integer pair inside the enlarged polygon, which includes
every vertex. The weighted overlap in centiseconds is at least 68 and
8 respectively in the signed directions. Divide by 100 and by 144.

We found the example with continuous optimization on the enlarged
sets, then searched for integer coefficients among the nonzero
positions. Its verification needs no optimizer. Neither the example
nor any choices in its construction affect the registered score.
