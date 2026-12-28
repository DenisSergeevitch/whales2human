# Two certificates for one movement measurement

[Plan](plan.md) · [Numbers and replay](README.md)

The general problem is optimal recovery of a linear functional with
bounded observation errors. See [Ettehad and Foucart (2021)](https://doi.org/10.1137/20M1328476).
Estimating common responses from continuous overlapping observations
has precedents such as [Ehinger and Dimigen (2019)](https://doi.org/10.7717/peerj.7838).
Here we allow bounded individual variation and ask about the contrast
of **actual individual contributions** on a fixed schedule.

## The two bounds are sharp

Index one call at one lag by i. Let t be its sample and j its
date, class and lag. If each contribution f is bounded in absolute
value by B, and the range within j is at most 2δⱼ, then write

    fᵢ = βⱼ + eᵢ          |βⱼ| ≤ B−δⱼ          |eᵢ| ≤ δⱼ.

Indeed choose βⱼ in the intersection of [max f − δⱼ, min f + δⱼ]
and [−B + δⱼ, B − δⱼ]. These intervals intersect by the two bounds.
Conversely the decomposition gives both bounds. This equivalence
does not require zero-mean deviations. A requirement that deviations
average to zero would be a different model.

Write T = Σ lᵢ fᵢ, with lᵢ the signed weight in the plan. Each
reading yₜ sums the contributions active at t plus an error nₜ
with |nₜ| ≤ ε. For any set of sample weights w,
estimate T by Σ wₜ yₜ. Put qᵢ = lᵢ − wₜ for each contribution.
The largest absolute error over the box of β, e and n is

    U(w) = Σⱼ (B−δⱼ) |Σᵢ in j qᵢ| + Σᵢ δⱼ |qᵢ| + ε Σₜ |wₜ|.

Each term is attainable by taking the sign of its coefficient in
the error. These signs can be chosen together. This calculation also
works for a time shift of the entire schedule or a fixed known
background that has been subtracted.

Now maximize T subject to y = 0 and the same box. Call this maximum R.
Any maximizer and its negative give exactly the same readings. Every
estimator must therefore err by at least R in one world. Conversely the
half difference of two feasible solutions sharing **any** readings lies
in the box and gives zero readings. Their targets differ by at most 2R.
For a specified nonzero trace the possible range can be smaller.

To see that an estimator attains this worst-case guarantee, attach
multipliers −w to y = 0. Maximizing T − Σ wₜ yₜ over the box gives
U(w) above. The finite linear program is bounded and feasible at zero.
Linear programming duality gives R = min U(w). A proposed w is useful
even without exact optimality. On a new trace meeting the assumptions,
T lies within U(w) of the estimate. If that interval includes zero,
the estimate alone does not settle the sign.

## Reducing the program

For fixed β write S for its sum over the contributions at time t.
Independent bounded deviations can bring this within the error budget
if and only if |S| ≤ ε + Σ δⱼ. Once this is checked at each time,
no remaining deviation is used twice. The maximum of the local
weighted sum equals the minimum over real h of

    Σᵢ at t (lᵢ−h) βⱼ + Σᵢ at t δⱼ |lᵢ−h| + ε |h|.

This follows by the same duality with just one measurement equation.
The minimum of this piecewise linear function is reached at zero or
one of the active weights lᵢ. Feasibility prevents a decrease to
minus infinity. Bound each local score by all these affine expressions.
A time with all weights zero needs only its feasibility check.
Identical sets of class-lag indices and weights share the same constraints.
Their multiplicity still counts in the total score.

[The implementation](bounds.py) divides all amplitudes by B, uses c
rather than l during optimization and divides the final score by 50
times the number of dates. The local score multipliers suggest a
weighted average of the candidate h values. The difference between
the two feasibility multipliers adds the price of a binding range.
The verifier simply treats the resulting weights as arbitrary numbers.

For the other side, fix the proposed class levels. Start each individual
deviation at its lower bound. The total increment must be in the
interval that keeps the resulting trace between −ε and ε. Choose its
feasible value closest to the increment that fills just the positive
weights. Fill contributions in decreasing order of weight. Moving
any available increment from a smaller weight to a larger one never
lowers the objective. Negate the resulting sum at each sample to
obtain a feasible noise sequence.

## Covering the full boundary

With common δ, each U(w) equals a + bδ + cε for fixed weights.
The slopes are nonnegative by the triangle inequality. A necessary
condition for R ≥ .012 is that **every** such line reach .012.
Lines with c > 0 therefore give lower bounds on required ε at every
δ. The maximum of these lower bounds and zero is still valid.

In the other direction two allocations attaining at least .012 at
two budget pairs can be mixed in any proportion. The mixture meets
the corresponding interpolated bounds. Thus straight lines between
feasible pairs bound the required ε from above. [The search](frontier.py)
examines all upper knots and intersections of lower lines, sufficient
because the discrepancy is linear between those points. At the largest
gap it solves for another feasible point and another lower line.

The numerical optimizer only proposes certificates. For boundary
searches it aims just above the target, at 25.0005 instead of 25
per date in the summed normalized score, to leave room for rounding.
The actual feasibility check requires at least 25. Proposed levels
are rounded in units of 1/(2520 × 10⁹) of the cap, usually after
multiplication by 1−10⁻⁷. Sample weights are rounded in units of
1/(10⁸ times the least common denominator of the call weights).
Every accepted lower allocation and upper error is checked using
integers or fractions. Widths between points also use exact fractions.

## Discarding unrestricted neighbours

Assume exact common curves in classes 0 and 1 and arbitrary
class 2 contributions, all bounded by B. Without noise, retain times
containing only those first two classes. Each retained row gives one
linear equation on their 100 levels. Since each arm has unit weight
per date, the contrast row is proportional to 50 ones and 50 minus
ones. If it is in the row span, the contrast is determined even if
some levels are unknown.

Otherwise a null vector changes the contrast. Multiply it by a small
enough positive constant to respect B and to keep every discarded
time's residual within B. There are finitely many times. At each
discarded time, one unrestricted contribution cancels the residual
exactly. This proves nonidentification. To determine **how much** can
be hidden, put all times back into the program above.
