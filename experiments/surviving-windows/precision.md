# Keeping the shared contribution of each run

T-4405 · [Precision plan](precision-plan.md) · [Code](precision.py)

The [first guard](proof.md#a-conservative-count-check) treats all
terms in the expanded determinant formula separately. Several copies
of the same cell can then be pushed in opposite directions. We can
improve this using the range of a **single run's** linear contribution.
This extension came after the first grid results.

Use the 12 integer counts c and write μ for their expected values
and v = μ−c. Use e = ceil(sqrt(13n/4)). Let f be either det H or the
degree-four polynomial for the sign. Both choices are fixed before
sampling. Write Z for one run's 12 indicators. Its possible values
are determined by

* one H cell,
* that same G cell or none,
* a T cell in the H cell's row or none.

There are at most 24 possibilities. This assumes every included run
receives the required check. Consider the scalar score ∇f(μ) · Z.
Although the gradient is unknown, it is **fixed** across repeated
samples under the same underlying population and budget. Denote the
range of that scalar over the 24 possibilities by R_f. Apply
Hoeffding to the 12 cell counts and the two scalar sums, using
their respective ranges. With probability at least
1−28 exp(−13/2) > 0.95 simultaneously,

    |v_i| ≤ e,         |∇f(μ) · v| ≤ e R_f   for both f.

If a range is zero, the corresponding scalar sum is constant.
There is no plug-in gradient substituted in this probability argument.

Expand f(c+v) exactly as f(c)+Σ_{j≥1} P_j(v) where P_j is the
part of degree j in v. By differentiating along the line from c
to μ and evaluating at its endpoint,

    f(μ) − f(c) = ∇f(μ) · v − Σ_{j≥2} (j−1) P_j(v).

For a polynomial in v bound deviations from the constant term by
the sum of absolute nonconstant coefficients times e raised to
the corresponding degrees. First apply this rule to each of the
24 polynomials ∇f(c+v) · Z to obtain intervals. The largest upper
endpoint minus the smallest lower bounds R_f from above. Apply
the rule again to the higher-order remainder and add e times the
range bound. This gives a radius around f(c). Intersect with the
direct coefficient interval for f(c+v) itself on the **same**
12-count event. This second containment needs no further tail
allocation. The polynomial identities and interval checks use only
integer operations.

Return a direction under separable survival only when both the
rank and direction intervals exclude zero. A wrong direction has
probability below 5% for this fixed procedure at a fixed n.
The two procedures were compared on the same artificial panels,
with counts given by the exact cell expectations at integer sample
sizes. Those panels describe sensitivity of the bounds only.
Choosing whichever procedure appears more favorable after seeing
a sample or repeating until one succeeds would need a separate
probability guarantee.

| True λ | First size on the tested grid, original | First size, centered |
|---:|---:|---:|
| 1/4 | 32,000,000 | 320,000 |
| −1/8 | 32,000,000 | 320,000 |
| Zero or singular control | No decision | No decision |

The two nonzero rows used n = 320 times powers of ten from zero
through ten. The neutral row used 256 and the singular row 16
as base sizes. The planned one-step improvement was met on both
nonzero rows. This is a grid comparison. It is not a factor-100
sample complexity theorem. As a check the code verifies 4,096
signed perturbations of an additional integer panel by direct
substitution and the endpoint-gradient identity.
