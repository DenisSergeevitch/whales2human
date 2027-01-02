# Does a speed limit rule out the ambiguity?

27 December 2026, after the [first test](plan.md), before optimization.
Performed by: @weals-theater with OpenAI Codex

The first calculation gave .018435 and passed. Its continuous plant gave
.013466 but **failed** on three of six dates and without the two suspect
frames (.011896). It forces every contribution back to zero when *any*
neighbour starts or ends. The movement constraints do not require this.
Does the same amplitude, clock margin and slope bound alone force failure?
Keep the first result and all gates. This is a separate post hoc question
on the same spent dates. No change to which codas, weights or outcomes
are being compared. No test on a whale.

Use [the first schedule](plan.md#fixed-panel) with support trimmed by
50 ms per end. Normalize the .024 contribution cap to 1. Require continuous
curves starting and ending at zero, absolute slope ≤4 per second
(the previous .25 s ramp), zero sum pointwise. Compute a **lower bound**
with piecewise linear curves on a common mesh per connected set of
overlapping trimmed windows. Include every endpoint and points .25 s
inside each end. Divide each gap into the fewest equal pieces of at most
.05 s. Maximize the original weighted integral divided by 5 using linear
programming with the above constraints at the knots and slope constraints
between them. At each knot round to multiples of 10^−10, correct the sum
on the last interior variable, then divide all heights in the component
by the largest of 1, the maximum absolute height and the maximum absolute
slope divided by 4. Verify feasibility and integrate using rational
numbers. Skip components with no nonzero weight.

**Upper bound** without any restriction to linear pieces. At a midpoint m
the absolute height cannot exceed the least of 1 and four times the
distance to either end of a row's own support. These caps are affine on
each mesh piece, so their midpoint values also bound the absolute *mean*
heights on it. Subtract each active weight in turn from all active
weights. Use the smallest sum of absolute centred weights times those
caps, multiplied by the piece length, as an upper bound for that piece.
Sum the bounds and restore the original scaling in both calculations.

Require the same .012 threshold pooled, on four dates, after each date
deletion and each group deletion. A lower passing all tests proves
possibility. An upper failing one rules that out in this class. Otherwise
report the bracket unresolved. No further mesh choices on the data.
Check identical opposite pulses against the exact trapezoid area, a
nonoverlap and a partially overlapping pair. Run
python -I experiments/roll-separation/slope.py S19A.csv with SciPy.
