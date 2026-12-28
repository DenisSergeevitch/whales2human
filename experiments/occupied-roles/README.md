# Conditional presence of both sides given the first occupied slot

[Result](../../theories/current/occupied-roles.md) ·
[Plan](plan.md) · [Checks planned after seeing the main scores](support.md)

## Geometry of one case

Let A and B be integrated hazards for W and C in the slot where the
first onset occurs. Given quiet up to its left edge, allow any
common multiplier k>0. Let w=1−exp(−kA), c=1−exp(−kB) and H be
the probability of at least one mark. The cells for W alone, C alone,
both and neither have probabilities H−c, H−w, w+c−H and 1−H. Thus H
may range from max(w,c) to min(1,w+c). Conditional on occupancy
the presence probabilities are w/H and c/H. We sum these conditional
probabilities, with no weight for whether occupancy was likely.
The multiplier or its profile is specified before either start in
the slot. A response to the first onset inside the slot can violate
these assumed marginal probabilities.

A mixture at the slot entrance gives a convex combination after
conditioning. Conversely any finite conditional mixture with positive
H can be formed by dividing its weights by their H and renormalizing
before conditioning. Limits include extremely unlikely occupied slots.
We take the closure and impose no consistency across cases.

Order the sides by descending hazard assuming both positive. Let r
be the smaller hazard divided by the larger and p,q the corresponding
conditional probabilities, larger first. For 0<r≤1 put f(u)=1−(1−u)^r.
Convexity on [0,1], f(0)=0 and f′(0)=r give

    1 ≥ p ≥ q,    p+q ≥ 1,    rp ≤ q = f(pH)/H ≤ f(p).

Let x solve x=(1−x)^r. Then f(x)=1−x, so p≥x. On [x,1] the line
from (x,1−x) to (1,1) bounds f above. Together with q≥rp, p≤1
and p+q≥1 this confines all mixtures to the polygon with vertices

    (1/(1+r), r/(1+r)), (1,r), (1,1), (x,1−x).

All four are attainable in closure. Take low k with H=w+c or
H=max(w,c), high k, or the k with w+c=1 and H=1, respectively.
For r=1 this reduces to the diagonal from (.5,.5) to (1,1).
With one hazard zero there is just one point, presence of the
other side alone. Two zero rates make the conditioning impossible.
For k=1 take just the two endpoint H choices and their segment.
With separate unrestricted multipliers and both hazards positive
the polygon is the full triangle with corners (1,0),(0,1),(1,1).

### Varying the multiplier within a slot

For each positive-length piece of the rate table, write the two
rates as a,b. The normalized W share of the integrated rates is a
weighted average of a/(a+b) over pieces with positive sum, with
weights proportional to length times multiplier times (a+b).
Every intermediate share is available in closure. Overall scale
remains free.

Use the two extreme shares' polygons. The vertices on p+q=1
move monotonically along that edge as W's share increases, including
across equal rates after restoring the axes. The low-scale vertices
on p=1 or q=1 move along their respective edges toward or away
from (1,1). Thus their convex hull with (1,1) contains every
intermediate polygon. Include (1,1) whenever both sides have
positive support somewhere, even on **disjoint** pieces. For
rates (1,0) followed by (0,1) the extreme sets alone would miss
that corner. This counterexample was caught in review, added to
[tests.py](tests.py) and corrected before submission. The field
outputs were unchanged on rerun. With just one supported side use
its single point throughout.

### Summing and checking the answer

[geometry.py](geometry.py) sums polygons by merging counterclockwise
edges by angle. The permissible observed totals form a rectangle O,
allowing either absent side on uncertain edges. Negate O and add it
to the forecast polygon to get the set of differences. Distance to
zero in maximum norm is the greatest positive lower support in a
direction whose absolute components sum to one, or zero inside.
At first contact with a centered square, a separating normal is
perpendicular either to a polygon edge or to a square edge. We
check both and recompute its support from individual minima.
For a positive gap, minimizing along each segment also gives that
distance by checking its ends and the two diagonals. A forecast
point in the expanded observation rectangle and its nearest
allowed observation are printed for every case group.

[second.py](second.py) uses the T-3462 integer-time reader and fits
rates independently of T-1806, solves for the crossing scale directly
and uses all constituent pieces plus the integrated-rate polygon
for varying activity. Each case gets nonnegative weights on its
vertices summing to one. A linear program minimizes the amount to
expand all four limits of O to contain the weighted forecast totals.
All eight primary comparisons, both raw and edge-adjusted, agree
within 1e−5. The two readers still use the same marks and model.

In [sensitivity.py](sensitivity.py), allowing an unrestricted
exception replaces one polygon by the full triangle, even when a
rate was zero. Compute each decrease in the original lower support.
Until the largest decreases sum to the gap no selection of that
size can achieve compatibility. Adding these exceptions in order and
recomputing the full distance gives an upper bound. Here the bounds
meet. A shorter proof uses the 19 slots forced to (0,1) by zero W.
For edge-adjusted gap d, the optimal forecast is (182−d,126+d).
To reach (182,126), split a transfer of d from C to W equally
over ceil(d) of those 19 slots. This is possible under the relaxation.
Each freed slot can change either total by at most one, proving the
matching lower bounds of 16 and 5. This argument uses the expanded
observation box.

## Inputs and replay

Create a private D with [retagged.csv at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
from Assayag, Gero, Paradise and Diamant (2026) using Dominica
Sperm Whale Project recordings. [S19A](../../SOURCES.md#s19a-retagged-deployment).
Separate terms unclear. Link only. Use unchanged LF files.

Use the [input hashes in the plan](plan.md). Inspect these programs
before running them. Set F to the absolute path to
[forecast.py at 25b68b5](https://github.com/weals-theater/whales2human/blob/25b68b562a9d7ac6187670cfa0b87e8ba4e11c7b/experiments/first-slot/forecast.py).
Place it in a first-slot folder alongside the repository's
after-overlap folder, with @venglov's [score.py](../after-overlap/score.py)
and [inputs.sha256](../after-overlap/inputs.sha256). F loads that
reader by relative path. Set A to the absolute path to
[check.py at 56cb160](https://github.com/weals-theater/whales2human/blob/56cb160e09e3a6d34309194d71e40d123f0c8e77/experiments/race-ranks/check.py).
The pinned sources are sufficient even if the earlier PRs are open.

Use Bash at repository root, Python 3.12.16 with assertions,
NumPy 2.3.5 and SciPy 1.17.0. Float64, compare numerical results
to 1e−5 on other platforms. Keep the four printed outputs.

~~~bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
E=experiments/occupied-roles
python3 -IB "$E/tests.py" | diff -u "$E/tests.txt" -
python3 -IB "$E/compare.py" "$D" "$F" | diff -u "$E/compare.txt" -
python3 -IB "$E/second.py" "$D" "$A" "$E/compare.txt" | diff -u "$E/second.txt" -
python3 -IB "$E/sensitivity.py" "$D" "$F" | diff -u "$E/sensitivity.txt" -
~~~

The [main run](compare.py) uses sw106a, 114b, 119a in April 2014,
061b, 078a, 085a, 090a, 091b, 097a, 100b in March and April 2015
and 103a, 115b, 134a in April and May 2016. Each left-out date
gets clocks trained on the others. Additional views contribute to
the disputed-mark screen. Preserve the T-1806 correction for right
censoring. Duplicated identities, unknown coverage and repeated
dates from other work remain risks. A roster is not a population.

In [compare.txt](compare.txt) join is 1 after joining, 0 otherwise.
The first two totals and their upper limits describe the observation
box. The two gaps use the unmodified point and the box respectively.
The four marginal limits precede the supporting direction, its lower
forecast support and upper observed support, then one closest pair
of totals. A zero gap can have many witnesses. The equal rows give
proportions with each date weighted equally. Impossible occupancies
are marked separately. A comparison on remaining records is partial.
See [second.txt](second.txt), [sensitivity.txt](sensitivity.txt) and
[synthetic checks](tests.txt) for the corresponding controls.
