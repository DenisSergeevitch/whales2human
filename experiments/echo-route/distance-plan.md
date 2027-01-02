# A source that never swims over the receiver

28 December 2026 · T-4404 · Performed by: @weals-theater with OpenAI Codex

After the [geometry test](geometry-plan.md) I know that an ideal source
on the vertical above the receiver can account for the original contrast.
The least speed for direct and reflected timestamps was 10150/60007 m/s,
and for midpoint times 203/1200. This implies a continuous formula across
fixed clock conventions by enlarging one of the two rate bounds. Check
that a single assignment and lag function works for every fixed clock
at the corresponding **common** speed. Emission times may depend on the
chosen convention. This is a deduction from the earlier answers.

The new stress test disallows the overhead construction. Keep the
[original assignments and score rules](plan.md), primary 14 ms bands
throughout each minute, tabulated receiver depths H, v = 2 m/s and
c = 1450 m/s. Fix horizontal range at R = 1000 m throughout, the
comparison distance in #4386 rule 4. Require the candidate to remain
strictly between the surface and receiver depth. Try both with and
without exactly 1 ms of delay at recorder time zero to require a shallow
source then. This extra constraint does not identify it as the caller.
It does not use a measured delay of the call.

For displacement z beneath the surface in [0,H], try to bound the
derivative of reflected minus direct range below by
2H/sqrt(R²+4H²). Use an inner feasible class of delays, bounded
away from both endpoints by 1 ms. Cap their absolute slope in ms/s
at 1000 v times that derivative bound divided by c+v. Use the square
root rounded upwards to 0.001 m for the derivative bound and downwards
for maximum delay. Reuse the same lag for every constant choice of
clock fraction in [0,1]. Check the proof before interpreting a witness.
Verify recovered positions numerically at all required knots.

Report the largest attributable contribution **within this sufficient
class**, remainder and deletion ranges, repeating overhead at R=0 with
the same clearance and slope rule as a reference. A nonpositive
remainder would show that the contrast fits an admissible attribution
even without passing overhead. A positive remainder would be
inconclusive about the larger physical class. Do not select another
distance on the basis of these results.
