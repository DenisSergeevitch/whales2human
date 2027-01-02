# Can another three-check method do much better?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

This is a fixed-horizon comparison of the two constructed populations
A and B in the [original plan](plan.md). Draw regimes independently
for each window. Allow any fixed finite number of retained marks per
window. No other observations, including a duration, inform that draw.
Check **at most three** distinct gaps in each window, even adaptively.
An observer could see all marks from all windows before the first
check. We require both classification error probabilities at most 5%.
These demanding bounds concern the specific example.

## What error control implies

For distributions a,b on observable histories let
ρ=Σ√(a_i b_i) be their affinity. Applying Cauchy–Schwarz to the
product of the sum and difference of their square roots gives

    TV = Σ |a_i−b_i| / 2 ≤ √(1−ρ²).

If both errors are at most .05 the probabilities of choosing A
must differ by at least .90. Thus ρ² ≤ .19. For independent
repetitions with the same design, affinities multiply. For a known
pair, choosing the larger likelihood has sum of errors Σ min(a_i,b_i)
at most ρ, so ρ ≤ .05 is sufficient. The two thresholds differ.

## A first bound by giving away extra information

Conditional on λ the retained states and marks have a common law in
A and B. One can give away that entire path. Given successive states
and a mark x, the conditional probability of adjacency is the
corresponding entry of D_x divided by that of M_x. These numbers are
affine in λ and valid at both endpoints ±1/4 by [nonnegativity](events.md).
The separate waiting histories are independent given retained states,
marks and λ by the product factorization.

Draw three independent bits conditional on λ with chance 1/2+2λ.
For each newly asked gap use the next bit to pick the upper or
lower endpoint probability and draw a reply with that probability.
Reuse any known reply. The interpolation is exact. The hypothetical
bits, plus randomness whose law is common to A and B, therefore
suffice to simulate the whole experiment. Their count is sufficient
to regenerate them in uniform random order. The exact [count
laws](budget.txt) have TV 9/1024 and affinity about .999959613201.
The necessary affinity criterion on this more informative experiment
requires at least 20,560 windows. The loss of information in going
back to actual gap replies can be very large.

## Stronger bound from the marks themselves

The [following calculation](power-plan.md) was developed after the
[shortest separating example](span.md). Condition on any retained
word. In the contrast basis its consecutive mark matrices are

    T_s = [ 1/2   s·3/20 ],    s = ±1.
          [ s·3/20   0   ]

For any nonempty segment let B be their product. Divide by the
upper-left entry. The absolute off-diagonal entries of the normalized
product are at most 1/3 and the bottom-right at most 1/9. Indeed
the ratio of the second to first coordinate of the initial row (1,0)
changes from h to s·.15/(.5+s·.15 h), preserving |h|≤1/3 and
positivity of the first coordinate. Reverse the segment for the other
off-diagonal ratio. For the bottom-right entry append one mark,
using .15/3 in the numerator and at least .45 in the denominator
relative to the preceding upper-left entry. The singleton case is
immediate. Joining two segments gives an upper-left entry at least
8/9 of the product of their upper-left entries.

Specify three gaps in positional order and their three answers. The
word splits into four nonempty segments. The coefficient of λ³ in
the joint word and answer probability uses the contrast coordinate
at every cut. It is the product up to sign of two outer off-diagonal
entries and two inner bottom-right entries. Divide by the common word
probability. The absolute ratio is bounded by

    (1/3)² (1/9)² (9/8)³ = 1/512.

The first two raw moments cancel and the third differs by 9/32768.
Every full leaf probability conditional on marks therefore differs
by at most δ=9/16777216. Fewer than three answers give no difference.
For a fixed random seed and a given adaptive leaf the positions are
specified by the earlier answers. Ordering these positions in time
preserves the same bound.

To keep the denominator under control, include other answers on
either side of a gap. Each intervening diagonal answer matrix has
contrast to constant ratio at most 11/8 in absolute value for these
four λ values. After a mark |h|≤2/5 remains invariant since

    .15 / (.5 − .15·(11/8)·(2/5)) < 2/5.

The same applies reading backwards. With u the product of the two
ratios, |u|≤4/25. Conditional nonadjacency has probability

    (1/4 + λu) / (1+u).

On this rectangle it lies between 1/5 and 1/3. Averaging over the
posterior distribution of λ preserves the bounds. Thus a three-answer
leaf with m nonadjacencies has probability at least
l=(1/5)^m (2/3)^(3−m) under either law. One may pad shorter windows
by extra unrestricted marks in this experiment and complete early
stops to three distinct queries. Forgetting observations can only
increase affinity by Cauchy–Schwarz.

For the conditional leaf laws a,b we now have

    1−ρ = Σ (a_i−b_i)² / [2(√a_i+√b_i)²]
        ≤ δ² Σ 1/l_i / 8 = δ² (5+3/2)³ / 8 = ε.

This is uniform in the word, the positions and the decision tree.
Let each window's value at a local history be the smallest conditional
affinity attainable by any continuation on that window. Terminal value
is one. With all marks and the seed fixed, each global history fixes
local observations that factor across windows. At a query to one window
the sum of square-root probability products times its next values is
at least its current value. The other local values stay fixed. Backward
induction on remaining queries therefore bounds global affinity below
by the product of the initial local values, at least (1−ε)^N. This
covers interleaved checks. Integrating over the common law of marks
and seed and forgetting unused information preserve the lower bound.

## Consequences

* **Any three-check design** needs at least **84,057,030,004**
  independent windows by (1−ε)^(2N) ≤ .19. The [independent
  calculation](strength/README.md) reproduces the boundary and then
  sharpens it by retaining the dependence between leaf probabilities.
* For **six marks with checks 1,3,5** the exact single-window law
  gives 1−ρ about 7.81358 × 10⁻¹³. This particular design requires
  at least **1,062,720,402,992** windows by the same necessary
  condition. **3,834,004,920,156** suffice using likelihood and the
  .05 bound for this known pair, about 45.61 times the first lower
  bound. This decision needs the full supplied A and B laws.
* [Exact arithmetic](power.py) verifies the two inequalities on
  5,120 word, position and answer combinations of length six.
  Integer square roots, products rounded outward at every squaring
  or multiplication and checks on both sides certify the [reported
  boundaries](power.txt). The proof above handles longer words.

A method valid uniformly for the sign question must also distinguish
this hard pair. A method specialized to this pair does not solve the
uniform problem. Neither calculation estimates how much data any
actual field recording would require. The gap between identification
and useful precision is the central limitation of this design.
