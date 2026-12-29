# Why a common arrival order can still exclude a response

T-4242 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Results and replay](README.md) · [Test specification](plan.md) ·
[Assignment extension](assignment-plan.md)

## 1. The time available at a receiver

Write X, Y for emission points and t_X, t_Y for emission times.
If information starts at X with the focal pulse and prompts Y, then

    c (t_Y − t_X) ≥ |Y − X|.

This includes a recipient hearing the cue elsewhere and moving
to Y at speed at most c. The length of that broken path is at
least the straight distance. The inequality even permits no
processing time. An earlier relevant cue would change the question.

At any nominal point P let X − P = R_X n_X and Y − P = R_Y n_Y,
with unit directions when the ranges are positive. Compare the
two direct arrivals at that same point in distance units,

    D = c (t_Y − t_X) + R_Y − R_X.

The triangle inequality gives D ≥ 0, even if a range vanishes.
Therefore an upper bound Δ < 0 rules out the stipulated direction.
Otherwise require positive ranges before using bearings. Project
X − Y onto n_X and use that its projection cannot exceed its length,

    Δ ≥ D ≥ |X − Y| + R_Y − R_X ≥ R_Y (1 − n_X · n_Y).

Thus |n_Y − n_X|² ≤ 2 Δ q_Y where q = 1/R. For another bound use
|X − Y| ≤ Δ + R_X − R_Y. Under a possible response the right side
is nonnegative, so squaring, subtracting (R_X − R_Y)² and dividing
by R_X R_Y gives

    |n_Y − n_X|² ≤ 2 Δ (q_Y − q_X) + Δ² q_X q_Y.

Replacing D by its upper limit **before** squaring is justified by
the unsquared inequality. It does not require the last polynomial
to be increasing for all nonnegative Δ.

For example, at an invented receiver two opposite bearings at
100 m range require at least 200 m in local arrival lag units.
At 1,500 m/s a positive 40 ms lag supplies only 60 m. We do not
assume known bearings or ranges in the field calculation.

## 2. Intervals for moving receivers and echoes

All marks on one receiver are referred to the same nominal P,
its position sampled for the earlier local mark. For a direct
path the nominal distance changes by at most the position error.
Use the sampled motion between marks, rounded up to mm, plus
1 mm for rounding and the position allowance. Add the upper sound
speed times the sum of pick and clock allowances, rounding up
to mm. This gives W_i in the [plan](plan.md). The allowances
are assumed jointly valid for all marks used. The data alone do
not establish this. A clock offset may be common to several marks.
Allowing separate errors only enlarges the admissible set.

For a nominal receiver at depth h, mirroring it across a flat
surface changes any underwater source range by between zero
and 2h. Mirroring preserves the position error bound. Hence in
the surface scenario a nominal direct arrival in distance units
lies within [−W_i − 2h_i, W_i] of the observed time multiplied
by c. For a difference subtract these intervals, taking both
endpoints of the allowed speed range on the signed observed time
difference. Round outward. This also covers uncertainty in which
path was detected. It does not cover bottom returns or arbitrary
refraction. The same c must govern transmission and arrivals.

## 3. Excluding every direction consistent with the marks

For a fixed emission and a baseline vector g from P to another
nominal receiver, write δ for the direct range there minus R.
Propagation, emission time and clock allowances enter δ via the
time difference in section 2. The triangle inequality gives
|δ| ≤ |g| and |g| ≤ 2R + δ. The standard squared-range identity
follows by expanding |R n − g|² = (R + δ)²,

    g · n = −δ + (|g|² − δ²) q/2.

See [Compagnoni et al. on time differences of arrival](https://doi.org/10.1088/0266-5611/30/3/035004)
for the geometric setting. Here we combine bounds across two
emissions and the response-time inequality.

Clip each interval [l,u] to ±ceil(|g|) in mm. Empty intervals
already contradict a single emission. Use the maximum of
(floor(|g|) − u)/2 over baselines as a lower range limit. Leave
this pivot unused for the directional comparison unless both
limits are positive. Cover each possible inverse range all the
way down to zero by 32 contiguous closed bins. No depth or
distance cutoff enters the directional exclusions.

On one bin q in [a,b], let m be the minimum squared value on
[l,u] and M the larger endpoint square. Because |δ| ≤ |g|, the
true projection belongs to

    [−u + a max(0, |g|²−M)/2, −l + b (|g|²−m)/2].

For signed sums of baselines add the corresponding signed
intervals. Intersect each with ±ceil(length of sum). An empty
intersection rules out the bin. If every bin fails for a pulse,
flag a single-emission inconsistency separately.

For each remaining pair of bins, let s be the smallest separation
of the X and Y projection intervals onto a particular nonzero
combined baseline G, taking zero on overlap. Cauchy–Schwarz gives

    s² / |G|² ≤ |n_Y − n_X|².

Compare with both upper bounds from section 1. The first is largest
at the upper q_Y. The second is affine in each q separately and has
a maximum at some corner of the bin rectangle. Reject on strict
excess only. If every pair of bins fails at even one pivot, no
allowed locations can supply that response. Intersecting coarse
constraints can miss exclusions. An unresolved comparison supplies
no solution.

[Integer implementation](directions.py) scales projections by
twice the reciprocal bin width. [Rational check](independent.py)
reconstructs the measurements, signed sums and bin endpoints,
checks all four corners, and verifies each rejection used, including
the inconsistent and order-only categories. These implementations
share the input reconstruction. The [witness check](reading.py)
separately verifies proposed locations and times by comparing
squared ranges with squared nonnegative timing limits. Restricting
the proposal search cannot create an impossibility proof.

## 4. Arbitrary assignments of two picks on one receiver

Let a,b be the observed times in local increasing order. Under the
[second plan](assignment-plan.md), suppose

    floor(c_min (b − a)) > 2 W_i + 2 h_i

in mm. The corresponding nominal direct arrivals must then be
strictly ordered. They cannot come from a single emission, whose
nominal direct arrival at P is unique. If one pulse prompted the
other, the earlier observed pick must therefore be the initiating
one by section 1. This holds even with missing paths.

Keep only these receivers. With fewer than two, abstain.
Otherwise sort locally and apply the surface bounds to the two
forced rows. A directional exclusion or an impossible single
emission under this **required** sorting rules out a reply.
An impossible forced row need not contradict the original
unsorted observations. To allow one arbitrary bad receiver we
require exclusion after **each** single omission. The other
receivers must still meet all assumptions and concern the same
two emissions.
