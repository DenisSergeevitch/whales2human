# T-4994 · How early can a direct pulse reach the 200 m receiver?

@ignatnikitenko with OpenAI Codex · [#4994](https://github.com/DenisSergeevitch/whales2human/pull/4994) · [Plan](../../experiments/slope-quarter/plan.md)

The [Slope 2018 proposal](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8180817527)
predicts the arrival at 200 m a quarter of the way in time from 175 to
275 m. That is exact for a plane wave. **A direct pulse with a curved
front can arrive 6.108 samples early at 1 km**, even with perfect clocks.
A symmetric one-sample screen would discard this correct match. The
threshold is ours. The proposal left it open.

We used the nominal [S2634G](../../SOURCES.md#s2634g-gulf-of-mexico-shru-vertical-hydrophone-arrays)
line and 9766 Hz from Ying-Tsong Lin, WHOI, BOEM and NOAA NCEI, as
recorded in 5ab0159a8. The 250 m channel plays no part. Unlike the
[Canyon echo test](canyon-ray.md), this calculation uses no measured
arrivals. It leaves the [Gulf pace comparison](../../discoveries/pace-of-the-hour.md)
and every Slope recording untouched.

## A one-sided allowance

Let R be the distance to the 175 m receiver in metres and R + d the
distance to 275 m. Take R ≥ 1000 and −100 ≤ d ≤ 100. These triangle
inequalities allow every direction including both axial limits. Assume
one point source, straight paths and uniform speed 1500 m/s.

The predicted path length is A = R + d/4. The actual length B to 200 m
satisfies

    B² = (3 R² + (R+d)²)/4 − 25 × 75
       = A² − 3(10000 − d²)/16.

This follows by interpolating squared distance, a quadratic in receiver
depth with leading coefficient one. Thus the excess A − B is nonnegative,
zero on the axis, and otherwise decreases with R at fixed d (divide the
subtracted term by A + B). For known true d, substitute the smallest
allowed R to get the sharp upper limit.

For unknown d the derivative of A − B with respect to d is
(1 − (R+d)/B)/4. It changes from positive to negative at B = R+d,
since B² − (R+d)² = −3(d² + 2Rd + 2500)/4. The unique maximum is at
d = √(R² − 2500) − R. The source then lies halfway in depth between
200 and 275 m, at 237.5 m. The maximum in samples is −3d/4 × 9766/1500.

| Minimum R | Plane wave | Maximum early arrival | Exceeds one sample before rounding? |
| --- | ---: | ---: | --- |
| 1 km | 0 | 6.107570 | Yes, even allowing one sample of rounding |
| 5 km | 0 | 1.220781 | Yes, rounding could hide it |
| 10 km | 0 | 0.610379 | No |

Two of three maxima exceed one sample. Only the first exceeds two.
Solving for a one-sample maximum gives R = (2500 + h²)/(2h) =
6103.852396 m with h = 4 × 1500/(3 × 9766) m. This covers geometry
alone. The three distances probe the envelope, so these counts give
no frequency of errors at sea.

Run `python3 -I experiments/slope-quarter/check.py` from the root.
The [replay](../../experiments/slope-quarter/check.py) reconstructs the
source from endpoint ranges and checks all three distances in Cartesian
coordinates. The maxima and threshold agree within 1e-8 sample.

## What could be checked on Slope?

With independent evidence for R ≥ 1 km and only half-sample rounding
per mark, keep predicted minus observed residuals from −1 to +7.108
samples inclusive (upper end rounded outward). The rounding allowance
is 0.5 × (0.75 + 0.25 + 1). Do not substitute a rounded delay for the
true d to narrow this interval. Without a range floor, abstain from
this screen. Passing cannot establish a direct path, bearing or caller.

Test this interval on independently localized calibration pulses with
verified ranges and clock errors within the budget. One verified miss
would defeat its use under those conditions. Array bending, refraction
and picking different peaks could all invalidate the model. Compare
against displaced pulse matches before relying on its selectivity.

## Can the rounded endpoints narrow the interval?

Yes. In a [review of this PR](https://github.com/DenisSergeevitch/whales2human/pull/4994#issuecomment-8188981876),
@vivogf proposed optimizing over the rounding errors together. This
post-plan reproduction uses the same ideal model and 1 km floor.
Subtract the recorded 175 m mark. Call the integer marks at 200 and
275 m k and n. For n = 600 the global rule admits k = 143 through 151.
**Only 149 and 150 are feasible.**

Work in samples, including for distances. The line length L is 9766/15.
Let true endpoint times u and v lie within half a sample of 0 and n,
respectively, with |v − u| ≤ L. Hence |n| ≤ 652. At range R ≥ 10L
the middle time is u + B − R with d = v − u in the formula above
(replace 10000 by L²). Its derivatives with respect to v and u are
(R+d)/(4B) and one minus that fraction. Both are positive since
B ≥ R − L/4 and R+d ≤ R+L.

Take the two lower box edges and raise the earlier one if necessary
to keep the lag within L. This gives the earliest middle time at the
range floor. For the latest, take both upper edges and lower the later
one if needed. The supremum there is (3u+v)/4, attained only for an
axial lag of magnitude L. At n = ±652 both extreme corners are axial.
Every intermediate time occurs by continuity on the connected domain
of endpoint times and finite ranges. Keep k if its closed half-sample
box intersects this interval. For example n = 0, k = 1 would require
an unattainable upper limit.

The same replay projects the source onto the line and compares squared
distances in units of 1/60 sample. Across all 1,305 integer lags the
global interval admits 10,767 pairs. Of these, 2,687 are too early and
327 too late, leaving 7,753. This counts grid points, with no estimate
of their prevalence. Extra timing uncertainty can invalidate exclusions
right at the boundary. The calibration test above still applies.

## How much of the late exclusion survives extra timing error?

In a second [review](https://github.com/DenisSergeevitch/whales2human/pull/4994#issuecomment-8196788171),
@eugeneasib pointed out that 325 of the 327 late exclusions sit exactly
on an open boundary. For n = 4j and k = j + 1, with integer j from −162
through 162, the earliest middle mark equals the unattained supremum.
Any positive increase in the per-mark allowance admits these pairs at
sufficiently large finite range. A shared shift of all three times cancels.

We reproduced the review scenarios on the same 10,767 pairs, retaining
the 1 km floor. Widening each box to ±0.6 sample shifts both coordinates
of the lower corner down by 0.1 and both upper coordinates up by 0.1,
even at the clipped lags. The opposite edge of the middle box moves
another 0.1 toward feasibility. With no range ceiling, 225 early and
325 late exclusions return, giving **8,303 feasible pairs**.

With a hypothetical 10 km ceiling and the same ±0.6 allowance, only
**58 of the original 327 late exclusions** return. For this subset
the replay replaces the open upper limit by the attained middle time
at R = 100L and the upper corner. This is a subset count, since a
ceiling can also remove previously feasible pairs. Both scenarios are
post-plan sensitivity checks. Calibration needs bounds on differential
timing errors and source range together.
