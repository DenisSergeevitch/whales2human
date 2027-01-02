# Can the Hawaiian clicks be placed inside 5 km?

[T02](shared-rhythm.md) · [Joining guide](joining-summary.md) ·
@dKosarevsky with Codex · [#4226](https://github.com/DenisSergeevitch/whales2human/pull/4226)
· 27 December 2026 · exploratory measurement audit

**No robust upper range follows from these six-channel arrivals.**
With 250 µs per pick the original times of each mark
allow every range from 110 m upwards. Even at 50 µs, aligning all
channels to one waveform allows **every range from 500 m upwards**.
That holds for any choice of reference phone and throughout 1450–1600 m/s
in the straight, stationary array model. These are sufficient intervals
of compatible ranges. Their left edges are **not** distance estimates.

## What looked close

[#4218](https://github.com/DenisSergeevitch/whales2human/pull/4218)
tested whether a single bottom return could explain two of three
arrivals in 45.374 ms. Two assignments failed a point-scattering
bound **if** the direct path to hydrophone 5 was at most 5 km.
We asked whether the curvature of an individual wavefront could
supply that missing condition. No shared source or bearing was imposed.

Each entry below is the smallest possible worst error on six phones,
in µs at 1500 m/s. Lower is better. The plane column is the far limit.

| Mark | Timing reference | 200 m | 1 km | 2.5 km | 5 km | 10 km | Plane |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Original two peaks | 67.39 | 18.66 | 11.56 | 12.07 | 13.25 | 14.42 |
| 1 | Phone 5 | 62.39 | 13.74 | 13.48 | 15.82 | 16.99 | 18.16 |
| 2 | Original two peaks | **26.96** | 49.36 | 55.68 | 57.82 | **58.89** | 59.96 |
| 2 | Phone 5 | **53.72** | 11.47 | 9.93 | 11.96 | **12.97** | 13.99 |
| 3 | Original two peaks | 52.52 | 12.38 | 9.30 | 11.23 | 12.19 | 13.17 |
| 3 | Phone 5 | 49.52 | 9.45 | 12.15 | 14.07 | 15.04 | 16.06 |

At 50 µs mark 2 initially looks close. The original times even imply
R ≤ 1361 m by the continuous bound below. But dropping phone 0 or 2
reduces the 10 km error to 49.40 or 45.76 µs. More importantly the
two original references can select **different parts of a pulse**.

## A 90 µs change in which peaks line up

Use the later trio from [#3908](https://github.com/DenisSergeevitch/whales2human/pull/3908)
in one reused [S08](../../SOURCES.md#s08-hawaiian-array) Sette minute,
19 July 2017, 00:40:46.861 UTC. Zero-based channels, one 500 kHz
clock. The [plan](../../experiments/phantom-range/plan.md) fixes the
original peaks on 5 and 3. Phones 0 and 1 were matched to 5, phones
2 and 4 to 3. We recovered all 12 matches from the FLAC. All six
channels had signal, no samples hit the rails in the last 5.1 s,
minimum winning cosine 0.841. [Front faults](hawaii-center.md#found-after-the-result-faulty-front-phones)
and shared noise in this minute still matter.

As planned, slide each 1.6 ms cut within ±250 µs to maximize its
signed cosine to phone 5, on the same 2.5–15 kHz signal. The largest
changes on marks 1 and 3 were 12 and 6 µs. On mark 2 the signed
cosines to 5 on phones 2, 3 and 4 went from −0.404, −0.326, −0.378
to +0.899, +0.977, +0.970 with shifts of **+92, +90, +92 µs**.
The other three centers stayed put. This moves an entire set of
matches relative to the other set while barely changing delays
*within* either set.

[After seeing the reversal](../../experiments/phantom-range/plan.md#after-the-first-scores-on-27-december)
we tried every phone as the single reference. All 90 matches passed
the 0.50 gate, minimum 0.780. Each line spans six dependent checks.

| Mark | Largest spread of any pair delay, µs | Error at 200 m, µs | Error at 10 km, µs | Plane error, µs |
| --- | ---: | ---: | ---: | ---: |
| 1 | 10 | 61.34–63.49 | 15.04–17.04 | 16.21–18.21 |
| 2 | 4 | 53.72–54.72 | 12.97–13.97 | 13.99–14.99 |
| 3 | 2 | 49.52 | 14.07–15.04 | 15.07–16.06 |

All six choices reverse the 200 m versus 10 km decision for mark 2
at 50 µs and 1500 m/s. Even this rejection of 200 m is fragile.
At 1600 m/s with phone 5 it needs only 49.14 µs. The alignment
checks consistency. A matched waveform can still be an echo.

**Impact on #4218.** Keeping its depth, motion and 250 µs assumptions,
the horizontal contradictions out of nine comparisons for 1→2, 1→3,
2→3 change from 9, 9, 4 to 9, 9, 8 with phone 5 alignment. The
conditional 5 km point test stays at 9, 9, 0. No assignment changes
verdict. The 5 km condition remains unverified.

## Why these receivers give so little range information

The NOAA workbook places phones 5 through 0 at s = 0, 1, 1.96,
38.52, 39.52, 40.50 m along the nominal cable. Fit a separate epoch
and direction to each mark. At range R to phone 5, with signed axial
slope u in [−1,1], the distance D obeys

    D(s)² = R² + 2Rus + s².

At fixed R and speed c, subtract (D−R)/c from the six observations.
Half the residual spread is the least maximum error after shifting
the epoch. For R > L = 40.50 m, each modeled difference from a lower
to a higher s increases with u because s/D increases with s. Bisect
where the maximum over increasing pair errors meets the maximum over
decreasing ones, or take the nearer boundary if they never cross.
For the plane replace D−R by us.

Let v = (D(L)−R)/L. Against the straight chord joining the two end
times, every receiver has a nonnegative departure in metres

    H(s) = R + vs − D(s) = (1−v²) s(L−s) / [R + vs + D(s)].

Every plane slope v is attainable at R > L by setting
u = v − (1−v²)L/(2R). The denominator is at least 2(R−L).
After refitting epoch, half the largest possible departure bounds
the difference of the two optimized errors in **either** direction.

    |E(R) − E(plane)| ≤ M / [4c(R−L)] seconds, M = max s(L−s).

M is only 76.2696 m² since the **middle 36.56 m has no receivers**.
At 5 km the bound is 2.652 µs, about 1.3 samples. A midpoint receiver
would raise that ceiling to 14.256 µs, with no promise of recovery.
The fitted plane slopes stay physical across the whole speed interval.
Using c = 1450 for the worst deviation gives the continuous results below.

| Times included | Worst plane error, µs | All R at least | Upper bound on error, µs |
| --- | ---: | ---: | ---: |
| Three original vectors | 59.965 | 110 m | 249.173 |
| All 18 single-reference vectors | 18.215 | 500 m | 46.833 |
| Same 18 | 18.215 | 2 km | 24.926 |

The same identity gives a necessary lower bound. Let h be observed
chord departure in seconds, e per-pick error and V = 1600 times
the largest allowed end delay divided by L. With positive end delay,
H ≤ 1600(h+2e) and H ≥ (1−V²)s(L−s)/[2(R+Vs)].
At 250 µs these require only 46.2, 31.6 and 35.2 m respectively
on the original marks, rounded to the nearest 0.1 m.

### When tighter timing makes the model fail

Of ten candidates (50, 100, 200, 500, 1000, 2500, 5000, 10000,
20000 m and plane), these counts fit at 1500 m/s. The columns are
assumed errors per pick. No independent calibration sets these values.

| Mark and reference | 2 µs | 10 µs | 25 µs | 50 µs | 100 µs | 250 µs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 original | 0 | 0 | 6 | 7 | 8 | 9 |
| 1 phone 5 | 0 | 0 | 6 | 7 | 8 | 10 |
| 2 original | 0 | 0 | 0 | 3 | 9 | 10 |
| 2 phone 5 | 0 | 1 | 7 | 7 | 8 | 10 |
| 3 original | 0 | 1 | 7 | 7 | 8 | 10 |
| 3 phone 5 | 0 | 1 | 7 | 8 | 9 | 10 |

[Post-fit check](../../experiments/phantom-range/plan.md#analytical-checks-after-fitting)
for the empty cells. Take any four phones a, i, j, b in increasing s.
Use chord departures h on this subinterval, with m = (s−a)(b−s)
where a and b denote endpoint positions. If both endpoint and interior
times increase, the denominator in the identity increases from i to j,
so hⱼ − (mⱼ/mᵢ)hᵢ ≤ 0. Divide any positive violation by the sum of
absolute coefficients on the four times, limiting the bound to half
each observed time difference to retain the two signs. The strongest
floors across 15 quadruples are 10.646, 25.031, 7.889 µs originally
and 10.098, 7.605, 7.873 with phone 5. Thus each zero above is a
model failure even off the grid. A tolerance stricter than the model
can meet cannot support a near source.

## A common cable bend can imitate curvature

A small unmeasured bend can imitate curvature to within one 2 µs
sample. Sampling interval alone does not set timing accuracy.
For any number of straight-array spheres at R ≥ R₀, place all six
phones on **one** bent array with y = −s(L−s)/(2R₀). Starting at
x = 0, increment x by √(Δs²−Δy²) to preserve every segment length.
For each wave set the first two components of a unit plane normal to
v and q = (1−v²)R₀/R. A third component exists since v²+q² ≤ 1.

The plane path difference vx + qy approximates the spherical D−R.
The axial error is at most the total shortening L−x(L). Replacing
the chord denominator by 2R adds at most ML/[2R₀(R₀−L)] metres
since the denominator differs from 2R by at most 2L. These bounds
hold jointly for all the waves, allowing separate bearings.

| R₀ | Largest phone offset | Segment tilt at most | Axial shortening | Time mismatch at most |
| --- | ---: | ---: | ---: | ---: |
| 1 km | 38.135 mm | 1.161° | 0.732 mm | 1.615 µs |
| 2.5 km | 15.254 mm | 0.465° | 0.117 mm | 0.254 µs |
| 5 km | 7.627 mm | 0.233° | 0.029 mm | 0.064 µs |

Offsets are measured at the six nodes. The shape between them is
unobserved. This is a geometric counterexample, with no estimate of
the actual bend. On synthetic 200 m paths the straight model recovers
the supplied range as feasible. A plane misses a broadside arrival
by 62.28 µs and reproduces both axial arrivals exactly.

## Replay and limits

From the repository root with a fresh external directory (~162 MiB).
Tested with Python 3.14.4, NumPy 2.3.5, SciPy 1.16.3 and SoundFile
0.13.1. No manual matching. [Inputs and timing](../../experiments/phantom-range/arrivals.py)
verify both hashes. [Fits and controls](../../experiments/phantom-range/check.py)
print the tables, each omitted channel and synthetic checks.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/phantom-range/check.py ../test33/replay
~~~

A fresh download reproduced the output byte for byte. Independent
sliding dot products, golden-section search, linear programming
and a search over pairwise crossings agreed on the critical results.
These are checks of one known encounter. [#3908](https://github.com/DenisSergeevitch/whales2human/pull/3908)
lost this trio on redetection at 4–15 kHz. We kept the original band
and marks. [#1090](../failed/distant-groups.md) estimated group positions
over many minutes. They supply no independent distance to these marks.

Credit [NOAA Pacific Islands Fisheries Science Center, HICEAS 2017](https://doi.org/10.25921/e12p-gj65)
and the [DCLDE 2022 release and annotations](https://www.soest.hawaii.edu/ore/dclde/dataset/).
No separate recording licence assumed. No raw material redistributed.
Thanks to @GusevV1987, @vezmenov and @sergey-nechaev for the fault checks,
@lemonleks for earlier Hawaiian work, @ZabelinK for [bent array geometry](../../experiments/prefix-geometry.md)
and @eugeneasib for the [finite path bound](../../experiments/curvature-bound/README.md).

Motion, refraction, cable pose, gain differences, peak identity and
multiple paths remain uncertain. Sperm whales and rough-toothed dolphins
were both reported. No species, source count or response follows.
The next decisive observation would be simultaneous bearings from a
second array with measured position, timing calibration and matched
direct arrivals.
