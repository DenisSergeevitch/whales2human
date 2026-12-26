# Must the receivers also come back for the next credit?

T-3495 · after the first inverse bounds · 26 December 2026

[The inverse test](inverse.md) with a single constant displacement
already excludes R ≤ 3.15244 at m ≥ 4. An example turning sideways
permits R = 3.327516. This gap exceeds the 0.15 m target. In that
example the next focal series, 2189, limits where a turn can end.
Can this fourth observation sharpen the necessary bound? The choice
is informed by the fitted paths. Its effect on the lower bound has
not yet been scored.

Keep the all-direct inverse setup exactly. Use the first retained
pair on 2189, zero-based index 143, at nominal a time t+v after
the zero in the [first plan](plan.md). Here v denotes an interval,
not speed. Let W be the same nominal upper distance as U and V,
computed at this fourth mark. Restrict 0 < u < v. For any rational
α and β put z = α n + β y. Add to the expression bounded above

    z·(d−X(t+v)) + (W−R)|z|  ≥ 0.

For the separate free-point comparison omit d and replace W−R by
W. Extrapolate the added position using the very same endpoints
and acceleration. The combined bound for fixed d is

    (U−R + a s²/2) |p t n − u y + v z| / T
    + (V−R) |p s n + (T+u)y − (T+v)z| / T
    + R |p n + y|
    + a ∫[0,t] |(s+w)(u y−v z) − p s(t−w)n| dw / T
    + a ∫[0,u] |(u−w)y − (v−w)z| dw
    + (W−R + a (v−u)²/2)|z| − p L.

For free points replace all explicit R in this expression by zero
while keeping the same U, V and W computed at the trial radius.
The d term above is unchanged by adding z because the endpoint
coefficients of the extra extrapolation sum to −z. Use the same
trapezoidal and affine majorants from the plan on both integrals.
Retain all previous results. Predict a fixed-d bound excluding
R = 3.20 m with m ≥ 4 m. Report the strongest certificate found
and any remaining gap to constructions even if the prediction fails.
This refinement is exploratory. Verify it independently.
