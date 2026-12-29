# Follow-up after the 276-comparison result

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

The [original design](plan.md) missed its target at M=144. Both
implementations give 276 and a last feasible budget 164. Removing 085a
at the planned relative budget raises the count to 4,106. We know
these values before developing the following refinements. They are
exploratory. No verification draws have been taken.

## Exact block cost

Given n observed starts and b ≤ n/2 in one role, charge u per extra
start. Define J(b) as the largest possible completed shuffle reference
minus the extra changes forced by insertion and minus u times the
number inserted. At a mixed block, try inserting the less represented
role at a boundary between roles up to balance. On a constant block
charge one extra change if the other role is added at an end. Use
u=(1+r)^2/2 on the same grid as before. Check whether more insertions
can help. Verify against exhaustive short words and allocations.

First keep the earlier pair weights and replace only the intercept
k by max_b [J(b)−t h(b)]. Compare with an alternative in which we
verify the specific proposed majority **role** at selected single
starts and the difference at selected neighbors. A wrong name within
the other category should not matter. Bound J by an affine function
of the number in the proposed minority role over 0,…,n. This requires
identifying a true binary role for every single-start check. Also
compare to the sharp affine bound in h(b) with 0 ≤ t ≤ 1 and a
per-block choice between these three designs.

For a trial ratio q, minimize H−qF separately by block on the finite
upper envelopes of lines. Use bisection or fractional programming.
Proposals and known costs alone may determine all choices. Freeze
them before verification. Count one certified relation or one
certified role as a draw and also report the expected number of
endpoints, counting two on a comparison. Never treat these costs
as interchangeable field measurements.

## What can this comparison answer?

At M=0,72,144,200,229,230, give risk bounds, draws and last feasible
M on the chosen grid. Predict that at 144 the combined design can
reduce the count below 150, at 200 it still leaves a finite test.
The original 100-draw prediction has already failed. Compare the
last feasible budget to the trusted-credit edit threshold of 230
in #3974, derive a bound on any rule that can succeed when every
proposed credit is right but missed placements are unknown. Check
the most fragile omission (085a). Show the combined family respects
the risk cap by enumeration through length six and by checking every
chosen inequality for the real panel. Compare at least one result
with independent optimization. No field calls or new exclusions.
