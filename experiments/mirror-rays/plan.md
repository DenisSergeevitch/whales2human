# Does one false win calibrate a two-trajectory test?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

## What is known

In @eugeneasib's [#3305](https://github.com/DenisSergeevitch/whales2human/pull/3305)
the two-trajectory fit beat the model that generated a noiseless
mirror example. Its late loss was 0.265412 against 0.384487.
[#3560](https://github.com/DenisSergeevitch/whales2human/pull/3560)
used their difference as a stress threshold. It explicitly left
the false alarm frequency open. We have read the control,
the [model](../ble-track-forecast/plan.md), its
[implementation](../ble-track-forecast/run.py), the
[margin rules](../two-path-audit/plan.md) and the published field
summaries. No outcomes on the velocity panel below have been scored.

This study concerns the **constructed** geometry only. There are no
whale recordings, encounters, reserved data, private files, outside
requests, identified callers or recipients. We forecast the later
directions and inter-device delays of two assigned tracks from the
first 30 s. The rival explanation is one straight track plus a
stationary planar reflection with selective visibility. See
[#3301](https://github.com/DenisSergeevitch/whales2human/pull/3301).
[#3307](https://github.com/DenisSergeevitch/whales2human/pull/3307)
found no adequate mapped support for its proposed side reflector.
Our artificial side plane has no claim to existence at that site.
The [shared-rhythm guide](../../theories/current/shared-rhythm.md)
requires source validation before interpreting timing.

## Fixed generator and forecast

Take the original six bin centers 5,15,25,35,45,55 s. Coordinates
in metres, z upward, two stations A=(0,0,0), B=(280,0,0), relative
yaw zero, A minus B clock bias 100 ms. Time index t has position
at 15 s plus (t−15) times velocity. Each observation consists of
the unit vectors from A and B to each track and their range
difference (A minus B) divided by 1.5 m/ms plus the bias. Use exact
nominal bins, with no propagation correction to the trajectory
epoch, transmission loss, visibility filtering or fitted assignments.

First position P=(500,800,350). Use **every** velocity v with each
horizontal component in {−4,−2,−1,0,1,2,4} m/s and vertical component
in {−1,−.5,0,.5,1}, except the all-zero vector. Equal weight, 244
velocities. In each of three panels the first track is P with v.

1. Side reflection, primary. Q=(−1300,800,350) with velocity
   (−vx,vy,vz), plane x=−400.
2. Surface reflection, control. Q=(500,800,1386) with velocity
   (vx,vy,−vz), plane z=868.
3. Two direct sources, positive control. Same Q as the side case,
   velocity (1,3,−1) fixed as in #3305. This is a label about how
   the example was generated. Some cases may still admit a mirror.

Check the output for v=(2,−1,.5) in panels 1 and 3 against all six
losses in [the reference](../ble-track-forecast/result.txt). Require
absolute discrepancy at most .001. If this fails stop and investigate.
Use unrounded losses for all decisions. Record software versions and
any near-threshold margins. No data split or training across examples.

Copy the fitting rule of #3305 on the first three bins. Parameterize
both positions at 15 s, either two velocities or the first velocity
and its reflection v−2n(n·v) where n is the unit vector along
Q−P. Baseline bearing, B yaw and common lag bias are free. Use the
trial baseline length with B in its horizontal direction. Rotate
the predicted B rays by negative yaw. Normalize vectors dividing
by at least 1e−12. Minimize squared residuals in this order,
flattening arrays in row-major order.

* Each direction-vector component divided by 2 sin(2.5°).
* Lag errors divided by 5 ms.
* Both velocities divided by 5 m/s and positions divided by 4000 m.

SciPy least_squares, trf, x_scale='jac', max_nfev=100, other defaults.
Start at four baseline bearings 0,90,180,270 degrees in order.
Initial positions are normalized mean A directions per track times
1000 m, velocities zero, yaw the circular mean of predicted minus
observed B azimuths and bias the median observed minus predicted
lag at zero bias. Use the first minimum cost, even at the evaluation
cap. For persistence use normalized early mean directions by track
and receiver and early median lag per track. For each late track-bin
sum the squared scaled errors in the two rays and lag. Take the
square root of their mean over six track-bins, with no penalty.

For each real source require speed ≤10 m/s and horizontal distance
from A ≤4000 m and z≤868 m at 0 and 60 s. For a fitted image require
either such track to lie at both ends on the same strict side of
the perpendicular bisector plane as both receivers. The virtual
track need not pass the source screen. A quality pass needs physical
fits and no cap on the selected solution of **either** model.

## Decisions

Count two-path wins with loss strictly below persistence and image,
then those with image minus two strictly above .119075 and two below
persistence. Separately count the latter with the margin raised by
.01 to guard against rounding. Report relative wins using two/image
strictly below .265412/.384487 and two below persistence. For cases
passing the original absolute margin at 280 m refit the **same**
observations at 250 m and require that margin again, then both
quality checks at both lengths. For survivors check the margin and
quality at 89.037 m as a sensitivity. No amplitude gate is possible.
Do not treat excluded fits as correct classifications. Report
coverage, caps and physical screens separately.

Predict that at least 5% of the 244 side controls clear the larger
.129075 margin at 280 m, and that at least one clears the original
margin with quality at both 280 and 250 m. Report failures separately.
Require at least half the positive panel to clear the original
280 m margin for a useful positive check. Give counts for each
horizontal x velocity and the largest gain with its case. This is
a census of a specified grid. It cannot supply an ocean error rate.

## Independent geometry checks

At one receiver a real point and its image in a fixed plane lie
in a plane with that receiver and the reflector normal direction.
Thus each cross product of the two measured unit rays should be
perpendicular to one fixed normal. At each receiver stack these
six products as rows. Divide the least singular value by sqrt(6)
and use the larger result across receivers. Require at most 1e−10
for an exact mirror. Check exact rank separately using integer
cross products of unnormalized half-metre coordinates. Count true
pairs passing this test. Add two controls with identical velocities
for P and the side Q, namely (2,−1,.5) and (0,−1,.5). Check whether
the midpoint stays in a stationary bisector plane. Distinguish a
necessary angular condition from physical sufficiency.

Derive the conservative bound 4 sin(δ/2) for the score when each
ray may be off by δ. At δ of .01°, .1°, 1° and 5°, give exclusions
on the unperturbed panels and after independent rotations through
δ in uniformly random tangent directions. Use 100 replicates per
case and angle, NumPy PCG64(4035), angles in increasing order,
panels in stated order, velocities in ascending lexicographic
order. For each draw use standard normal triples in time, track,
receiver order, remove the component along the true ray and
normalize the remainder. Any exclusion of a true mirror beyond
the same bound plus 1e−10 invalidates the implementation.

Finally pair the side and two-direct scenes by v. Check when they
can share all reported rays and delays within **5° per ray and
5 ms per lag**. These scales are borrowed from the loss for a
thought experiment, not measured error bars. Construct midpoints
on the unit sphere and in lag. Compare a common fixed bias with
allowing a different single constant bias between explanations,
chosen to center all lag differences. Verify every witness directly.
Report how many such ambiguous cases still pass the forecast
margin in the positive panel. A perfect fit at true parameters
or a common record is a compatibility statement, never a proof
that a reflector exists. Supply a separate check of key counts
and the exact replay commands with aggregate outputs.
