# Can the ship's motion locate the three Hawaiian clicks?

[T02](shared-rhythm.md) · [Joining guide](joining-summary.md) ·
@dKosarevsky with Codex · [#4243](https://github.com/DenisSergeevitch/whales2human/pull/4243)
· 27 December 2026 · exploratory on one previously examined encounter

**We could not locate an individual source.** During each click train
the array moved only 6–9 m. A fixed source at 200 m and another at
20 km both fit each train at the original timing allowance. Extending
the track across ship turns gives much more leverage, but requires
linking the same source across more than an hour.

With ±5° bearing error and a 2 m/s speed limit, requiring one point
to fit mark 1 and **all 54 later runs** of its candidate group allows
both **7.14 and 39.48 km** at the
mark. For marks 2 and 3, the analogous test fails at **every** distance
under the same assumptions. Widening the direction allowance from 5°
to 8° admits examples for all three, including 4.99 km for mark 1.
These are horizontal distances to the array midpoint at reception,
measured from the source at emission. They cannot establish the 5 km
slant range to phone 5 needed for the [bottom test](https://github.com/DenisSergeevitch/whales2human/pull/4218).

## What we joined

[Wavefront curvature](https://github.com/DenisSergeevitch/whales2human/pull/4226)
gave no robust upper range. Here we matched the [same three marks](https://github.com/DenisSergeevitch/whales2human/pull/3908)
in 45.374 ms on 19 July 2017 to the derived [S08](../../SOURCES.md#s08-hawaiian-array)
delay tables from [#1090](../failed/distant-groups.md). All 24 train
clicks had unique time links by [#3133's rule](../../experiments/recheck-overlap-local-delay/plan.md#coverage-and-mark-links).
The three trains already depend on delay for detection. Species,
direct paths and caller identities remain unresolved. Both rough-toothed
dolphins and sperm whales were reported. The trio did not survive
redetection at 4–15 kHz. [Front faults](hawaii-center.md) can affect
the phone 2 minus 3 baseline despite the level check in #4226.

We found two public [one-second navigation feeds](../../SOURCES.md#s4243-sette-navigation)
from the same ship. GP170 and DEGGA give 316.19 and 315.65 m ship
displacement in the minute. We used internal GGA time. The catalogue
file clock drops the fractional suffix. We restored it for navigation,
including +0.861 s for the three marks. We kept the original clock
for the original group memberships. Five of 5401 seconds lacked a
GP170 fix and 13 lacked a DEGGA fix. Gaps were isolated. GP170 had
three repeated positions at distinct times. We retained them.

As in #1090, trail the inner phones 350.31 and 386.87 m along the
ship's path through water, use 1538 m/s and infer the cone angle from
the delay. The [plan and amendments](../../experiments/phantom-parallax/plan.md)
specify the clocks, interpolation and controls. This estimates the
tow, with no measured underwater heading, antenna offsets or elevation.

## Short baseline

On the port side, put a fixed point at the stated range on the
target ray. Predict every lag of that train by projection onto
the changing array axis. Entries are maximum absolute errors in ms.

| Mark, click line / train line | Clicks | Duration, s | Motion, m | 200 m | 1 km | 5 km | 10 km | 20 km |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 · 2593 / 510 | 10 | 1.736 | 8.78 | .465 | .102 | .171 | .179 | .184 |
| 2 · 2594 / 508 | 5 | 1.228 | 6.29 | .476 | .045 | .148 | .161 | .167 |
| 3 · 2595 / 509 | 9 | 1.590 | 8.07 | .414 | .069 | .140 | .149 | .154 |

At 0.50 ms per lag (250 µs per pick) 15/15 examples fit. At
0.10 ms only 2/15 do. Freezing the heading at the mark changes
these to 12/15 and 10/15. With DEGGA and varying heading the counts
are 15/15 and 0/15. These are dependent feasibility checks. A failed
example could improve with another position at the same range.

## Longer baseline, conditional on continuity

[#1090](../../experiments/far-groups-plan.md#exact-rules) estimated
**group** positions using constant velocities and a distance prior.
We keep its published assignments including sides. The target trains
fall in D, A and A. Those labels use the same encounter and do not
identify individuals. Replace the whole first leg by one target at a
time. Use each later leg's median bearing at the mean corrected start.
The resulting array displacements reach 11.08 km for D and 9.61 km
for A. Let the hypothesized source change velocity between observations.
The primary comparison allows ±5° per direction and tests 2 m/s.
Both are assumptions. No physiological speed limit is inferred.

| Link | Target azimuth | Later run counts, by leg | Minimum speed if initially ≤5 km, m/s | If initially ≥10 km, m/s | Two possible initial ranges at 2 m/s, km |
| --- | ---: | --- | ---: | ---: | ---: |
| 1 → D | 266.18° | 16, 21, 13, 4 | 2.051–2.067 | 0 | 5.48 and 45.77 |
| 2 → A | 252.15° | 60, 15, 45, 43, 44, 37 | 2.070–2.090 | 1.309–1.316 | 5.28 and 23.95 |
| 3 → A | 248.90° | same A runs | 2.133–2.153 | 1.279–1.287 | 5.43 and 33.14 |

Speed brackets run from a necessary lower bound to a verified
trajectory, rounded outwards. The conservative initial range floors
at 2 m/s are 5.332, 5.200 and 5.358 km to the nearest metre. Only D
admits a stationary point (one is at 18.56 km). The A tests share
the same later observations. Each uses a separate hypothetical path.

### What changes the answer?

- All 32, 128 and 128 side assignments fail the near test at 2 m/s.
  Only the original side sequence in each case admits a path at any
  range. Removing a single later leg admits a near path in 2/4, 2/6
  and 1/6 deletions respectively (D 5a or 5c, A2 leg 2 or 3, A3 leg 3).
  Freezing array position admits both near and far examples for all
  three. Near fits in that control can collapse toward the receiver.
- At ±3° neither A link fits at any range at 2 m/s. At ±8° all
  three allow both near and far. DEGGA and zero current preserve
  all three primary near rejections. [SAMOS](../../SOURCES.md#s1090s-samos-ship-track)
  admits a near path for mark 2. Its mark 1 floor clears 5 km by
  only 0.18 m, well below meaningful precision.
- At 1450 m/s both A links allow a near track. At 1600 m/s the
  D near test straddles the speed budget, and both A links fail
  the far test despite admitting paths at intermediate distances.
- Of six other mark/group pairings, 3 → C allows a near track at
  1.890 m/s. The best unrestricted speed brackets in m/s are
  1 → A 1.58–1.60, 1 → C 2.52–2.55, 2 → C 2.02–2.05,
  2 → D 0.60–0.61, 3 → C 1.87–1.89 and 3 → D 4.19–4.24.
  In particular 2 → D takes less speed than 2 → A. Convenience
  of a trajectory cannot select a caller.

## Do those medians describe one point?

[After the first fits](../../experiments/phantom-parallax/plan.md#after-scoring-the-leg-medians),
replace every later median by **each** contributing run at its own
start. The paths below satisfy the speed budget with travel time.
Examples are distinct feasible ranges, not endpoints of a confidence
interval. Failure rejects the one-point interpretation under this
model. It does not reject #1090's multi-animal groups.

| Link | Directions including target | Examples at ±5°, km | Examples at ±8°, km |
| --- | ---: | --- | --- |
| 1 → D | 55 | 7.14 and 39.48 | 4.99 and 59.31 |
| 2 → A | 245 | No solution | 6.02 and 27.44 |
| 3 → A | 245 | No solution | 6.02 and 27.52 |

For D at 5° the outer bounds are 6.964–39.720 km rounded out.
At 8° the first method gave 5.048 and 59.312 km, with a near
speed bracket of 1.978–2.004 m/s. A [second proposal](../../experiments/phantom-parallax/plan.md#after-the-side-and-pair-checks)
using emission gaps produced a verified path starting at 4990.59 m.
Its maximum error is 7.999° and its maximum speed 1.99901 m/s
rounded up. This is a borderline example of sensitivity.

**Two later runs already conflict for A.** [Rows 699 and 701](../../experiments/far-groups-codas.csv#L699-L701)
are 3.4779 s apart, bearing 235.373° then 246.225°. The unit vector
at the first bearing minus 85° (150.373° rounded) has nonnegative
projection on every ray of the first
5° wedge and nonpositive projection on every ray of the second.
The receiver step backwards in time projects to 15.992 m. The
source therefore needs at least that much movement, against at most
6.987 m at 2 m/s with travel time. It needs at least 4.57 m/s
under this model. These two observations alone do not involve the
target. They undermine the proposed continuation.

This particular proof disappears on DEGGA, with zero drift and on
SAMOS (bearing gaps 8.49°, 9.24°, 9.98°). The full A series still
fails at 5° in all three reruns, while D fits. A run's median delay
is assigned to its start. Differential heading error, within-run
motion, multiple emitters, reflections and measurement error could
all break a single trajectory.

## How to verify the bounds

For horizontal source positions X and receivers P, use emission times
t − |X−P|/c for reception times t. Let V be the maximum receiver
chord speed and w the maximum projected source step per reception
second over 64 evenly spaced directions. Minimize w by linear
programming inside the bearing wedges. The triangle inequality
bounds the change of travel distance by both displacements added.
Thus true maximum speed is at least w / (1 + (V+w)/c). Conversely
at speed budget U the **Euclidean** source displacement per reception
second is at most U(1+V/c)/(1−U/c). Projecting onto the 64 directions
relaxes this constraint. We check example paths with actual distances,
angles, increasing emission times and Euclidean speeds.

An independent check propagated reachable polygons. A shorter
post-fit proof uses just two later legs i,j and their inward normals
n,m at bearings azimuthᵢ−85° and azimuthⱼ+85°. Use 5a,5c for D
and 2,3 for A. Set N = 0.8n+m and H to its maximum projection
on the initial wedge's unit directions. For initial range at most
5000 m and maximum Euclidean step speed W in reception time, sum
the two wedge inequalities and split displacement at i to obtain

    0.8 n·(Pᵢ−P₀) + m·(Pⱼ−P₀) ≤ 5000 H + W (|N|(tᵢ−t₀) + tⱼ−tᵢ).

After the travel-time adjustment this requires at least 2.054,
2.041 and 2.141 m/s respectively, rounded down. These selected
inequalities verify the three rejections on the same data.

## Replay and limits

From the repository root with Python 3.14.4, NumPy 2.3.5 and SciPy
1.16.3. Use a fresh external folder for two public navigation files
(~16 MB). No audio download or manual selection needed. [Pins and
exact rules](../../experiments/phantom-parallax/plan.md) · [GPS](../../experiments/phantom-parallax/navigation.py)
· [joins](../../experiments/phantom-parallax/scene.py) · [bounds](../../experiments/phantom-parallax/movement.py)
· [controls](../../experiments/phantom-parallax/check.py).

~~~sh
python3 -I experiments/far_groups_clicks.py
OPENBLAS_NUM_THREADS=1 python3 -I experiments/phantom-parallax/check.py ../test34/replay
~~~

The first command rebuilt 995/995 runs from 12641 published clicks.
The second reproduced the same output byte for byte with fresh
navigation downloads. Independent joins and track calculations
agreed. This is one reused day, with no independent biological test.

Credit NOAA Pacific Islands Fisheries Science Center and DCLDE for
[HICEAS](https://doi.org/10.25921/e12p-gj65), Jaclyn G. Mazzella and
NOAA OMAO for [the new ship logs](https://www.ncei.noaa.gov/archive/accession/0165987),
Shawn R. Smith and colleagues for [SAMOS](https://doi.org/10.7289/v5qj7f8r),
@lemonleks for the detector, group windows and tow method, and
@SeiOkami for the overlap join. No raw tracks or audio included.

To resolve the range, identify the same emitter before and after a turn
independently of its direction, or triangulate simultaneous direct
arrivals on a second calibrated array.
