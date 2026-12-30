# A change of nearer side leaves a timing constraint

[May test](may-distance.md) · [Rule before applying it to May](separation-plan.md) · [Rational calculation](interval.py)

Use the third mark of each opening. Each mark must refer to the same
emission at both receivers, with a direct path and no gaps or clock
resets. A recorder may have an arbitrary fixed clock offset.

Suppose at the first emission R is at most half as far from the source
as S. Write d for the nearer range at emission, at least 10 m. With
sound speed 1450–1550 m/s, straight paths and receiver speed at most
5 m/s, the nearer path takes at most d/1445 s and the farther path at
least 2d/1555 s. The later arrival must trail the earlier by at least

    g = 10 (2/1555 − 1/1445) seconds.

Suppose the order and twofold advantage reverse at the next emission.
Subtract the two arrival times **on each recorder**. The common
emission interval cancels when comparing the resulting intervals.
The true R interval must exceed the true S interval by at least 2g,
or about 11.883 ms. Interchange R and S for the opposite direction.

Let x and y be the reported local intervals on R and S. For independent
clock rates within ρ of one and stamp errors within e seconds at each
end, a necessary condition for R first is

    (x + 2e)/(1 − ρ) − (y − 2e)/(1 + ρ) ≥ 2g.

Take ρ = 20 ppm and e = 0.5 ms. Test both directions. Equality is
allowed. A failed inequality excludes that switch under those assumptions.
Passing it cannot establish a switch. R and S correspond to B and C in
the original derivation. No assumption of the same caller across the two
openings is needed for this inequality.
