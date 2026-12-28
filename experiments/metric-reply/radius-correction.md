# Correcting a sufficient range test

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**After the first run, before retesting.** The unbounded test agreed
with the full metric LP. The 1 km forecast already failed because
14 of the 47 require more than 1 km even without causality. But
the [initial construction](radius-plan.md) gave a range bound up
to 961 m above the optimization lower bound, leaving three of the
other 33 undecided. Its first cross inequality was unnecessarily
strong. In a triangle around the two stars joined by an edge of
length v − u − R, the distance available from P_i to Q_j is

    A_i − u + (v − u − R) + B_j − v = A_i + B_j − 2u − R.

The original plan used v in place of u. Since v ≥ u, those
witnesses still work. But the resulting range estimates can be
much too large. For the edge itself to stay shortest one would
also need 2v ≤ A_i + B_j + d(P_i,Q_j) + R. The reply condition
only requires that **some** path be short enough. We can allow
the edge itself to shorten, provided that no receiver or measured
source distance shortens. We will check the resulting shortest
paths separately on artificial examples.

First-pass tight ranges and counts are preserved below using
metres rounded outwards. In the 47 the unconstrained minimum
radii ranged from [567,568] to [1225,1226]. For the reply test
the minimum was bracketed in [567,784], the maximum in
[1262,2119]. At a 500 m cap none qualified even without causality.
At 1 km, 33 arbitrary pairs fit, compared with 30 certified
replies, 14 impossible and three undecided. At 5 and 25 km all
47 fit both tests. The largest certified cost of the reply
constraint was between 79 and 961 m. Keep all panels, thresholds,
rounding and the separate full optimization unchanged.
