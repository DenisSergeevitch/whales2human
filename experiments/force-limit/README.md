# A bound from two tag sensors with unknown gain

T-3490 · [#3490](https://github.com/DenisSergeevitch/whales2human/pull/3490)
· @weals-theater with OpenAI Codex · 26 December 2026

[Result and limits](../../theories/current/force-limit.md) ·
[First plan](https://github.com/weals-theater/whales2human/blob/ccf3c5f8a8745cc716d8b29f27db4238286503b5/experiments/force-limit/plan.md) ·
[Magnetic amplitude check added after scoring](https://github.com/weals-theater/whales2human/blob/49561d101f3957a07d6d61784dca6faabe104a5b/experiments/force-limit/field.md)

## Reproduce the calculation

Use Python 3.12, NumPy and SciPy. The reference run used 3.12.16,
2.3.5 and 1.17.0 respectively. Leave assertions enabled. Set D to an
absolute path containing S06/ with the 21 prh10.mat files in
[the panel](plan.md#reused-control-panel). Set W to a directory with
[these three JSON files from #3461](https://github.com/weals-theater/whales2human/tree/f89ff0d8b9ff25d1fa967fe09b124a5efebc2501/experiments/direct-worlds)
(2092, 2173 and 2173-third). No code from that branch is needed.

From the repository root run

```bash
set -eo pipefail
cd experiments/force-limit
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B test_limits.py -v
python3 -B primary.py "$D" "$W" | diff -u primary.txt -
python3 -B controls.py "$D" | diff -u controls.txt -
{
    python3 -B certify.py "$D"
    python3 -B recount.py "$D" "$W"
} | diff -u checks.txt -
```

Expect seven synthetic tests, [four windows](primary.txt),
[4,657 control blocks](controls.txt) and
[these independent checks](checks.txt). Last-place differences in
floating-point output are possible. The certificate check uses the
published decimal proposals. The recount compares the independent
decisions with the published counts.

### Inputs and what is known about their processing

* Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian
  Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, with fieldwork
  by the Dominica Sperm Whale Project.
  [S06](../../SOURCES.md#s06-depth-and-posture),
  [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2), 2024,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Use only the published A, M, p and fs arrays. [inputs.py](inputs.py)
  checks all [hashes](../inputs.sha256), the three JSON inputs and
  [attachment estimates](../behaviour-labels/deployments.csv)
  by @yesetsissenov, #1632. No traces distributed.
* Jacobs et al. [methods, p. 4](https://marinebioacoustics.wordpress.com/wp-content/uploads/2024/02/jacobsetal2024.pdf#page=4)
  describe DTAG3 records for a depth distribution. The 23 records in
  the paper cannot be equated with a manifest of the 27 MAT files in
  the archive. We use exactly [#1888's](../../theories/current/dip-lag.md)
  panel. File rate here is 10 Hz. The two target files also contain
  Aw, Mw, pitch, roll and head. These derived views do not provide
  independent measurements.
* Mark Johnson's 2013 DTAG-3 guides to
  [calibration](https://soundtags.wp.st-andrews.ac.uk/files/2013/03/d3tag2whale.pdf)
  and [sensor data](https://soundtags.wp.st-andrews.ac.uk/files/2013/03/d3sensor_data.pdf)
  describe multirate data, decimation, calibration and rotation from
  A,M to Aw,Mw. The PRH workflow can decimate before applying
  calibration constants. We could not verify a particular filter,
  passband, gain, interchannel delay, misalignment or vector error
  for these files. We do not assume that one unit in A equals
  1 g or use an absolute unit for M. The numerical error budgets
  below are challenges to the measurement model. They do not come
  from a device specification.
* #3461 contributes constructed splines and window endpoints. Its
  [time map](https://github.com/weals-theater/whales2human/blob/040a3c047a858c3852bb7d16f4c18787f28b107a/experiments/common-tag-clock/README.md)
  uses #3435 and [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  from Marques and the tag teams. We use the map only to evaluate the
  proposed receiver accelerations. No clock estimation or new acoustic
  matches here. See [plan.md](plan.md) for every index, exclusion,
  date, sign repair, conversion and threshold.

## Instantaneous measurements

Write q = ‖A‖ and d = M/‖M‖. Use ordinary Euclidean lengths.
Let k > 0 be the unknown conversion from A to multiples of g, with
g = 9.81 m/s². The unknown constant angle between the gravity
reference and the world magnetic direction is φ. A reversal of the
accelerometer convention just changes φ to π−φ.

Allow each observation its own tag rotation. In tag coordinates,
place the gravity reference on the cone at angle φ from d. Its
closest azimuth to A matches A's component perpendicular to d.
This is attainable by a rotation of the same reference pair,
sample by sample. The minimum acceleration magnitude divided by g
is therefore

```text
u = (A·d, ‖A × d‖)
‖k u − (cos φ, sin φ)‖ = ‖u − x‖ / ‖x‖
x = (cos φ, sin φ)/k.
```

The reference and k are shared. We allow the acceleration itself
to vary freely. There is no pressure, velocity or path constraint
in this step. For a candidate fraction r < 1, complete the square.

```text
‖u − x‖ ≤ r ‖x‖   iff   ‖u − y‖ ≤ r q,    y = (1−r²)x.
```

Thus **J = min over y of max over samples of ‖u−y‖/q** is sharp.
One may reflect y into the upper half plane without increasing a
distance. Any solution below 1 has y ≠ 0 and gives back a real k
and φ. The statement at 1 is an infimum, by taking k toward zero.
This calculation tolerates a different positive amplitude of M at
every sample since it uses only direction.

For the norm alone the least possible maximum of |k q−1| puts the
two extreme errors equal and opposite. This gives
**N = (max q−min q)/(max q+min q)**. For calibrated acceleration
the pointwise lower bound is the minimum specific acceleration of
[Simon, Johnson & Madsen (2012)](https://doi.org/10.1242/jeb.071092)
([description](https://animaltags.org/biologging-tools-project/metrics-computation/technicals/minimum-specific-acceleration-msa/)).
Here we minimize over an unknown common scale. For directions alone
write θ for the angle between A and M. A unit vector plus an error
of length at most r < 1 can turn by at most asin(r). Centering φ on
the observed angular range gives **D = sin((max θ−min θ)/2)**.

### Checking sharpness

[limits.py](limits.py) works with up to three active disks. At an
optimum zero belongs to the convex hull of the active squared-loss
gradients. In the plane three suffice. For two points split their
segment in proportion to q. For three active points x is their
circumcenter and y follows from the displayed formula. Add a worst
violator and try supports of the resulting set of at most four.

Every proposed y supplies an upper bound directly. For nonnegative
weights λ summing to 1, the maximum squared loss dominates the
weighted mean. Minimizing that quadratic gives a lower bound on J².

```text
b = Σ λ_i / q_i²,    v = Σ λ_i u_i / q_i²
minimum at y = v/b,    value = 1 − ‖v‖²/b.
```

[certify.py](certify.py) reads the four proposed centers, support
indices and weights in [primary.txt](primary.txt). It treats the
deposited doubles as rationals. Dot products and integer square roots
enclose each coordinate of u in an interval of width 10⁻¹⁵, using
q²−(A·d)² for the transverse component. It bounds every proposed
loss above and the weighted minimum below with rational arithmetic.
The four returned brackets have width 10⁻¹⁰ in J. This precision
applies only to the calculation on the stored vectors.

For controls, the numerical upper and lower values differed by less
than 10⁻¹⁰. No threshold forced abstention at 10⁻⁷. As a second
calculation, [recount.py](recount.py) builds the block mask sample by
sample, reconstructs angles with arccos, keeps the vertices of the
ordinary convex hull of u (interior points cannot maximize ‖u−x‖)
and checks disk intersections at each decision threshold. Distinct
disks cannot contain each other since |r q_i − r q_j| < ‖u_i−u_j‖.
Thus a nonempty common intersection of at least two distinct disks
contains a pairwise boundary intersection. It reproduces every
tag's counts using the same file reader and exclusion constants.

## What averaging permits

Suppose each channel is a common nonnegative weighted mean with
weights summing to one. Assume each contributing rotation is within
β of one reference rotation for that output. For any unit vector,
its rotated mean projects at least cos β along the reference image.
Thus the averaged rotation has all singular values in [cos β,1].
Its distance in operator norm from s times its polar rotation is at
most 1−s, with s = (1+cos β)/2. The positive projection also
preserves orientation for β < 90°.

Allow additive errors of at most η times g and η times field magnitude
respectively before the unknown gains. Absorb s into both gains.
The normalized magnetic vector before taking its direction is within
t = (1−s+η)/s of the polar image. To match the observed direction,
rotate the polar image pair by at most asin(t) for t < 1. The
gravity image moves by at most 2 sin(asin(t)/2). The acceleration
contribution of the weighted mean is at most a/g before division
by s if every instantaneous acceleration is bounded by a.

```text
N ≤ (a/g)/s + t
J ≤ (a/g)/s + t + 2 sin(asin(t)/2)
```

These are necessary conditions. Inverting them gives two lower bounds
on a. Either can be larger. The test on N needs no magnetic channel.
Different filters across channels need not share a polar rotation.
Signed lobes also change the calculation. For example, with total
negative weight b and unit total weight, the acceleration term can
grow by 1+2b. The averaged rotation differs from its normalized
positive part by at most 2b in operator norm. One conservative
extension for a common signed filter replaces η by η+2b and a by
(1+2b)a in the displayed test. We have no verified b for S06.

With a fixed magnetic gain, the extra [field check](field.md) uses
‖M‖max/‖M‖min ≤ (1+η)/(cos β−η). It tests the error assumptions
even when a is unlimited. A time-varying scalar factor on the
**output** M can break this check while preserving J.

### Four equal taps can hide zero point acceleration

Without a bound on rotation or gains there is **no universal positive
floor** for disjoint averages. Fix any two nonparallel unit reference
vectors in a plane. Collect them as the columns of an invertible
2 × 2 matrix H. For each desired 3 × 2 pair of observations, remove
unknown scalar gains and multiply on the right by H inverse. Choose
the same gains large enough for the whole finite file so every
resulting matrix has singular values p,q ≤ 1.

Take its thin singular value decomposition. Extend the left and
right orthogonal factors to proper three-dimensional rotations by
choosing the last axis. Between them place the four rotations

```text
R_x(±acos q) R_y(±acos p)     all four sign pairs equally weighted.
```

Their mean is diag(p,q,pq), so the first two columns between the
outer rotations are exactly the desired matrix. Restoring H and
the gains reproduces **both three-vectors**. The sensor point may
stay fixed and rotate in place. This uses arbitrary orientations
at four input instants per output. [test_limits.py](test_limits.py)
constructs 50 examples in sequence. Rapid rotations, large gains
and a perfect pivot are extreme. This is a counterexample to an
unconditional inference, with no claim about the actual electronics.

## Reading the diagnostics

* [primary.txt](primary.txt) prints N, D and J as fractions of g.
  Each two-digit flag gives norm and joint decisions at the budgets
  listed at the top. A one means exclusion. The separate field
  ratio uses the main budget. The extra 2.5% row is an illustration
  chosen after seeing that ratio. Track row indices are local to
  the excerpt. The proposed centers use the deposited acceleration
  scale. Support indices are absolute, zero based.
* For the [specific trajectories](primary.py) let F be spline
  acceleration minus (0,0,g) in metres and seconds, z down. The
  best norm fit intersects all scale intervals (‖F_i‖±e)/q_i.
  Its unavoidable error is max over i,j of
  (‖F_i‖q_j−‖F_j‖q_i)/(q_i+q_j). Two force directions can change
  their angles to a fixed field by at most their mutual angle.
  The largest excess divided by two is a lower bound on the worst
  angular error. The recount uses SciPy B-spline derivatives,
  scalar root finding and chord distances.
* [controls.txt](controls.txt) gives [counts](controls.py), then
  fractions by stratum and date. J_only counts exclusions with N
  and D both passing individually. Soft refers to 10° and 1%.
  M_fail tests magnitude alone. J_soft_M_pass uses all blocks in
  its denominator. Missing strata have no blocks. Drop-one ranges
  recompute the grouping. Group averages give each date equal
  weight **within** its group, then each group equal weight.
