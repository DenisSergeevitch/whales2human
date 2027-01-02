# A tighter geometric bound when both summaries use the same clicks

Post hoc, after the primary scores, 27 December 2026. Keep exactly
the main comparison, including the same 300 m allowance. Try replacing
the secant branch by L whenever r−0.5>L. Keep 2L otherwise. Report the
same three results and compare with the original sufficient screen.
The stronger assumption here requires noiseless positions compatible
with the **same** equally weighted sample for range and direction,
before any error in the vector summary.

The secant bound is conservative when the exact median horizontal radius R exceeds the entire path length L. In that case the endpoint-to-summary distance is at most L.

Let q be either endpoint, D its closed disk of radius L and O the recorder at the origin. A continuous radius-R path point exists even for an interpolated median. The disk of radius L about that point implies that all path angles, including q, fit in an arc strictly narrower than π. Therefore the circular mean direction u belongs to that arc and the path crosses its ray. Write s=Ru. Suppose s outside D. Rotate u to angle 0 and reflect if necessary so q has nonnegative angle.

The intersection of D with the ray is a closed radial interval [a,b]. Since s is outside, R>b or R<a. In the former case let H be the marks of radius ≥R. In the latter let H be those of radius ≤R. At least half the marks belong to H because R is a median. Every h of H must have strictly positive angle. A mark of the same radius on the zero ray is outside D, and any mark at negative angle within our arc is even farther from q. In particular q cannot have angle zero.

Because u is the equal-weight circular mean, the sum of sines of all marks is zero. There are at least as many H marks as negative-angle marks. Thus there exist h in H with angle α>0 and k at angle −β<0 such that sinβ≥sinα. Since δ=α+β<π, this implies β≥α. The radii h₀=|h|, k₀=|k| straddle R since k does not belong to H. Hence δ<π/2, as otherwise |h−k|≥max(h₀,k₀)≥R>L.

Traverse the path from q. If k comes first, between it and h is a point y on the mean ray. The radius of y is on the other side of R from that of h, so |y−s|≤|y−h|. Therefore |q−s|≤|q−y|+|y−h|≤L, a contradiction.

If h comes first, the distance from h to s is bounded by the greater of its distances to h₀u and k₀u by convexity along that segment. We have |h−k₀u|≤|h−k| by angle order. Also |h−h₀u|=2h₀sin(α/2)≤2h₀sin(δ/4)≤h₀sinδ≤|h−k|, using δ<π/2 and the distance from h to the line through k. For the middle inequality, sinδ=4sin(δ/4)cos(δ/4)cos(δ/2) and cos(π/8)cos(π/4)>1/2. Thus |q−s|≤|q−h|+|h−k|≤L, again impossible.

The condition R>L cannot simply be omitted. The small-radius construction in [geometry.py](geometry.py) gives a counterexample. This argument also relies on the radius median and mean direction using the very same weights. It need not apply after unmodelled preprocessing.
