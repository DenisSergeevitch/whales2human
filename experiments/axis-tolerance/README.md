# Replaying T-3808 · A tolerance on the five-metre axis

Performed by: @weals-theater with OpenAI Codex

[Result](../../theories/current/axis-tolerance.md) · [Plan](plan.md) ·
[Parent geometry](../attached-source/README.md) · [Independent challenge
by @alitsvin](https://github.com/DenisSergeevitch/whales2human/pull/3796)

## Inputs and terms

Set D to the external directory with the four files from
[T-3495, including original URLs, digests and credit](../attached-source/README.md#external-files-and-credit).
No downloads by the programs. The input names are s19a.csv, pairs.csv,
sw15_090aprh10.mat and sw15_090bprh10.mat. Dominica Sperm Whale
Project fieldwork as retagged by Assayag, Gero, Paradise and Diamant
([S19A](../../SOURCES.md#s19a-retagged-deployment), aab40e2).
Linked marks from @lemonleks ([T-3074](../../tools/coda-pairs.md),
986269c). Separate data terms unclear, links only. Pressure, sample
rate and A's uncorrected head and pitch from Jacobs, Gero, Malinka,
Tønnesen, Beedholm, DeRuiter and Madsen
([S06 v2](https://doi.org/10.17632/msvscjgtfp.2),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).
Inherited [T-3435](https://github.com/DenisSergeevitch/whales2human/pull/3435)
clock from S429C, Marques and tag teams. One spent encounter, other
views not held out. Only synthetic trajectory parameters and summary
checks are supplied. No original measurements redistributed.

## Replay the claims without optimization

From repository root in Bash, assertions on. Tested on Linux, CPython
3.12.16, NumPy 2.3.5 and SciPy 1.17.0. Leave D outside the checkout.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
E=experiments/axis-tolerance
python3 -IB "$E/lower.py" "$D" | diff -u "$E/lower.txt" -
python3 -IB "$E/axis_audit.py" "$D" | diff -u "$E/axis_audit.txt" -
python3 -IB "$E/verify.py" "$D" "$E/cert-1.json" "$E/cert1.json" | diff -u "$E/verified.txt" -
python3 -IB "$E/axis_dense.py" "$D" "$E/cert-1.json" "$E/cert1.json" | diff -u "$E/axis_dense.txt" -
```

[inputs.py](inputs.py) pins the [selection](../attached-source/sample.py)
which checks all four digests. Both independent programs share that
selection, observations and clock. [axis_audit.py](axis_audit.py)
reconstructs directions separately, computes the exact-time lower
bounds with integer projections, and rechecks the original construction
and #3796's 1.605 m timing screen. The two displayed heading fits
minimize the worst discrepancy and maximize the count separately.
[axis_dense.py](axis_dense.py) uses SciPy splines and directly
solves for receipt corrections on opposite sides of the two windows.
Its fine grid is a cross-check. Floating-point last digits may vary.
Only [verify.py](verify.py) tests the full continuous paths.

## A bound on all paths

Let t be a nominal A arrival in seconds and e the true emission.
Since the offset norm at e is exactly 5 m and A moves at most 5 m/s,
the physical travel time is in [5/1505,5/1495]. Thus e−t is in
[−0.0005−5/1495, 0.0005−5/1505] with width W. Take any ordered
triple of nominal times with gaps u,v. Here both exceed W.
The interpolation fraction at the middle emission is increasing
in its own time and decreasing in the other two. Its full range
is [(u−W)/(u+v),(u+W)/(u+v)]. Project the middle proxy to the
corresponding part of the segment joining the two outside proxies.
Call the distance r.

For X=S−A, the acceleration norm is bounded by four. Project the
interpolation residual onto its unit direction. The scalar linear
interpolation error is bounded by the maximum second derivative
in absolute value times the two true gaps divided by two. This
follows by subtracting a quadratic vanishing at the two endpoints
and applying Rolle's theorem twice. Changing the two endpoint
vectors by at most δ perturbs a convex combination by at most δ,
changing the middle vector costs at most δ again. Hence

```text
δ ≥ max(0, r − 2(u+W)(v+W)) / 2.
```

This holds simultaneously for all triples. [lower.py](lower.py)
subtracts an extra micrometre before halving. The independent
[audit](axis_audit.txt) reads the stored binary angles as rationals
and uses degree 65 Taylor approximations with a conservative remainder,
rounding coordinates on a 10⁻¹⁸ m grid. It allows for this rounding.
An additional test bounds the maximum A depth at e using motion and
nearby pressures. If the nominal upward component exceeds that depth,
the difference must also be covered. This check gives zero here.

## A bound from exhibited paths

Each JSON file has an integer array um with three coordinates each
for A, B and the raw vector V, in micrometres. The 250 ms knot origin
is the earliest pressure time rounded down to a knot. On each span
take four consecutive controls. For normalized span time w the cubic
weights are (1−w)³, 4−6w²+3w³, 1+3w+3w²−3w³ and w³, divided by six.
These cubics are twice continuously differentiable. The **actual**
source is S=A+5V/‖V‖. It need not move in the direction it faces.

Convert each span to cubic Bézier form. For four controls a,b,c,d the
new controls are (a+4b+c, 4b+2c, 2b+4c, b+4c+d)/6. The control hull
contains the entire curve. First and second differences scaled by
3/h and 6/h² give derivative hulls for interval length h. Repeated
midpoint subdivision tightens the enclosures. With L=V·V, α=V·V′/L
and β=(V′·V′+V·V″)/L, the derivatives of the offset are

```text
5 (V′ − αV) / √L
5 (V″ − 2αV′ + (3α² − β)V) / √L.
```

[Continuous verifier](verify.py) checks L>0 and encloses all these
operations using integer intervals rounded outward after products,
reciprocals and square roots at scale 10¹². It refuses any inconclusive
piece after 12 subdivisions. No candidate needed more than five.
The code checks each pressure value at its own rational mapped time.
For unrounded bounds use the assertions. Printed checks are rounded.

For each credited pair, solve approximately for emission times implied
by the two ends of each receipt window, using iteration only to propose
a common rational e. For each receiver verify strict opposite signs of
1500(t−e)−‖receiver(t)−S(e)‖ at its window endpoints in seconds.
Continuity implies a solution, the speed limit implies uniqueness.
The proxy distance uses S(e)−A(e) and a one-micrometre guard after
comparison to the independent trigonometric evaluation. For an
uncredited pair adjust the two local times oppositely toward equality
by at most 0.499 ms. If distance between those two receiving positions
is H and H>1500|t₁−t₂|, an interior point on their underwater segment
emits at (t₁+t₂−H/1500)/2. Check strict margins and disjoint emission
times for *all* 226 pairs. [Interval scores](verified.txt).

## Optional search record

A numerical fit is only a proposal. Early exact-Hessian runs, including
a varying-heading initial path and a coarse pilot, stalled and were
stopped. Rotating the old world-fixed example to the median heading
and using limited memory yielded good candidates after 130 iterations.
Both hit the iteration limit. In particular one raw fit reached
2.0702 m/s² for A and failed. A further optimizer pass did not reliably
improve feasibility. We projected violated constraints toward their
linearized feasible sides, then checked the rounded controls from
scratch. An early scratch export overwrote knot duration with a
projection step size. The independent replay caught the wrong length
and that file was discarded. Only the certified controls support the
claim. An exploratory acceleration combination at approximate times
gave no stronger bound than the exact-time triples.

[search.py](search.py) uses CasADi 3.7 or later with IPOPT (tested
3.8.2). Set OUT to an empty temporary directory outside the repository.
The proposal can depend on the numerical build. The proof above does
not require it to regenerate bit-for-bit.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
E=experiments/axis-tolerance
for sign in -1 1
do
  python3 -IB "$E/search.py" "$D" "$sign" "$OUT/start$sign.json"
  python3 -IB "$E/search.py" "$D" "$sign" "$OUT/end$sign.json" 250 1.80 "$OUT/start$sign.json" 0.18
  python3 -IB "$E/verify.py" "$D" "$OUT/end$sign.json"
done
```
