# A spacing test from two local gaps

[T-3971](https://github.com/DenisSergeevitch/whales2human/pull/3971)
· [Result](../../theories/current/echo-spacing.md) · [First plan](plan.md)
· [Unknown rates, planned after the first score](rate-plan.md)

Performed by: @weals-theater with OpenAI Codex. Codex derived the bound,
implemented two checks and wrote the report. This is a reproducibility
check and exploratory extension of [T-3326](../ble-missing-middle/echoes.md).

## Reproduce in under a minute

Python 3.11 or later, standard library, from the repository root. No
download, random choices or manual labels.

```sh
python3 -I experiments/echo-spacing/score.py
python3 -I experiments/echo-spacing/check.py
python3 -I experiments/echo-spacing/rates.py
```

- [score.py](score.py) reports exclusions by date, equal-date percentage
  point differences, deletion ranges, decoys and missing measurements.
  The [post-review file check](https://github.com/DenisSergeevitch/whales2human/pull/3971#issuecomment-8123181761)
  suggested by @crimeacs groups D comparisons by AMAR384 file. At 281 m
  find the file with the most D cases allowing a return, breaking ties
  by earliest file stamp. Report the range of their first track's
  middle picks (column a, index 1) at 16 kHz, exclusions inside and
  outside that file, and the equally weighted file exclusion rate.
  Expect 1/8 in that file and 55/59 outside on the full worksheet.
  Append `--details` for every pair, local sample gaps, lower limit in
  metres and list of failed tests. `inf` means neither common order works.
  Expect D/E counts 56/0 on the catalogue and 33/0 on measured peaks.
  For another pair of recorders use `reject((u, v), (B, h, k, e))` with
  signed gaps in integer samples, horizontal baseline and depths in
  metres (integers or fractions), and **gap** error in samples. Change
  the sample rate and speed in `minimum_squared` for the domain check.
- [check.py](check.py) reads the worksheet by column position and
  solves for a source instead of evaluating the ratio criterion.
  Expect 1,320 decisions in agreement (134 + 86 rows, six settings),
  1,728 admissible artificial images, and the checks below. This
  independently verifies the geometry, sharing the same interpretation
  of the timing margins. Assertions must be enabled.
- [rates.py](rates.py) prints required spacing for every E link or
  ≥90% of the links, compatible counts for two spacings and date
  deletions for a common rate ratio. Expect 35/67 compatible at
  89.037 m with 32 samples per gap, 67/67 at 281 m. An independent
  sweep checks these counts and each reported all-row and 90% boundary.

A separate Codex agent used log intervals from the worksheet and
recovered 56/0, 33/0, both pooled spacing limits and both 89.037 m
capacities at 32 samples. Its first checker missed the factor ½ on
the inverse hyperbolic cosine for the **gap** rather than squared-gap
ratio, and initially accepted a pair if either row was complete.
The agent fixed the scale and required both rows for the remeasurement
comparison. Neither correction changed the main programs or plan.

**Inputs and credit.** [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences and ADEON, held
by NOAA NCEI, through [@lemonleks' tracks](../../tools/whale-minutes.md)
using @abarsegov's separation method, then @wargoblin's
[worksheet](../ble-missing-middle/echo-pairs.csv). Same dates, versions
and file stamps as the [first plan](plan.md). Only this worksheet is
read. The program verifies its LF digest. The remeasurements are
peak picks on a channel guided by catalogue times. For the original
recordings, terms, matching and audio replay see [T-3326](../ble-missing-middle/replay-echoes.md).
No redistribution or new biological replication. Compare the vertical
receiver arrangement and additional path assumptions in
[T-2826](../../theories/current/canyon-ray.md).

## A sharp bound for two stations

Assume a common point emission, stationary flat surface and instruments,
straight direct and reflected paths, constant speed c and arbitrary
underwater source position. Ignore other surfaces, absolute arrival
times, bearings and amplitude. **The bound is exact for these two
local gaps only.** If a gap could reach the two-way vertical travel
time from its recorder to the surface, this implementation abstains.
It requires strictly positive horizontal spacing B.

Let x be half the extra distance (c times the delay divided by two)
at a recorder of depth h and horizontal range r. For a source at
depth z the return and direct distances are

```text
sqrt(r²+(z+h)²) = hz/x + x
sqrt(r²+(z−h)²) = hz/x − x.
```

Their difference is 2x and the difference of their squares is 4hz.
For 0 < x < h the source must have z ≥ x and the possible radius is
`r = sqrt(h²/x² − 1) sqrt(z² − x²)`. Conversely this radius gives
the two distances above with nonnegative right sides. The radius
decreases as x increases at fixed z.

Take two such gaps x ≤ y and their respective recorder depths h,k.
Write A = sqrt(h²/x² − 1), C = sqrt(k²/y² − 1),
t = sqrt(z²−y²), d = sqrt(y²−x²). At fixed t ≥ 0 the two
horizontal circles have radii

```text
r = A sqrt(t²+d²),   s = C t.
```

They intersect precisely for |r−s| ≤ B ≤ r+s.

- If A > C, the identity
  `(r−s)² − (A²−C²)d² = (C sqrt(t²+d²) − A t)²`
  gives the minimum, attained at `t = Cd/sqrt(A²−C²)`.
- Otherwise the difference reaches zero or approaches it as t
  increases. For equal gaps choose t = 0 for the minimum.
- Every greater positive B is possible. Once the difference is
  small enough, either the sum already reaches B or one can increase
  t until the sum reaches B. The difference there cannot exceed B.

Set q = y/x. Thus the squared infimum, in square metres, is

```text
max(0, (q²−1)(h²−k²/q²)) = max(0, h²q²+k²/q²−h²−k²).
```

Common speed and rate cancel. For equal depths the distance is
`h(q−1/q)`. With unequal depths, keep the station ordering. The
rightmost expression also works for q below one, by interchanging
the two stations and replacing q by its reciprocal.

**Timing intervals.** Try both choices of which track is direct, always
the same choice at both stations. Apply ±e to each signed gap, keeping
only positive values. If one interval becomes empty the choice fails.
Overlapping intervals allow equal delays. For disjoint intervals take
the upper endpoint of the shorter and the lower of the longer. This
minimizes q ≥ 1. The positive part above is nondecreasing on that domain
because, once positive, both factors in the product are positive and
increasing. Independent ±1 ms peak errors at 16 kHz allow the full ±32
samples per gap. These are assumed bounds, not calibrated precision.

## Find a possible source

In the independent check let T = z². The squared radii r² and s² are
affine in T. With stations at (0,0) and (B,0) the source's coordinate
along the baseline is `X = (r²−s²+B²)/(2B)`. A real perpendicular
coordinate exists precisely when

```text
4B² r² − (r²−s²+B²)² ≥ 0.
```

Maximize this concave quadratic over T ≥ max(x²,y²). If it is linear
with positive slope take a feasible point at its zero or above.
Then recompute both delays from the two unapproximated paths.
For 43E remeasured at B = 281 m, (X, perpendicular distance, z) =
(−1055.6555, 954.8762, 319.7265) m is one example. It gives
3504 and 3241 samples, within 32 of 3536 and 3209. These are local
model coordinates, not an estimated animal location. For 43D the
closest possible ratio is 3509/2997 in reverse station order, so
h = 900 m and k = 868 m yield 310.76 m.

## Let the clock rates float

Use only candidate echoes with positive gaps exceeding e. In sample
units a row allows ratios [L,U] of gap 705 to gap 384 as in the
[extension](rate-plan.md). With arbitrary sample rates every ratio is
multiplied by the same positive scale within a group. At fixed B and
depths h,k, allowed time ratios q satisfy

```text
h² q² + k²/q² ≤ B²+h²+k².
```

The positive interval [a,b] between the roots has ab = k/h and
`hk (b/a + a/b) = B²+h²+k²`. A common scale exists exactly when
all `[a/U, b/L]` intersect. Equivalently,
`R = max(1, max L / min U)` must be ≤ b/a. The absolute rates can
always be chosen large enough to keep every gap below the vertical
limit. No common absolute propagation times are imposed. The least
squared horizontal spacing is therefore

```text
max(0, hk (R + 1/R) − h² − k²).
```

The quantity inside is concave in each depth separately, so some
corner of the depth box minimizes it. Minimize **after** taking the
largest R across rate groups. This works even for separate groups
because the required spacing is nondecreasing in R at every depth pair.
Equivalently, at a fixed B one depth corner gives the widest allowable
spread for every group. Do not average station calibrations.

For a subset of size n try every possible largest L. Of rows with L
no higher, choose n with highest U, maximizing their smallest upper
end. The best spread over these trials is sharp since any optimum has
a largest L on this list. Each group now has a monotone sequence of
required spacings by count. Sorting those sequences together gives
the thresholds for total counts since all groups share the same
spread capacity. For the independent check sweep the scale intervals
at every left endpoint, requiring the same depth corner across groups.

At 32 samples the extremes are catalogue 9E and 52E, remeasured 9E
and 51E. For instance the catalogue forces a spread of at least
`(5121/4556)/(6674/7555)`. With **64 samples**, here are the limits
over the same reference candidates. At 281 m all fit throughout.

| Rate ratio | All 67, m | 61 of 67, m | Fit at 89.037 m | All 43, m | 39 of 43, m | Fit at 89.037 m |
|---|---:|---:|---:|---:|---:|---:|
| Shared | 190.12 | 145.70 | 46 | 186.01 | 133.03 | 33 |
| By day | 150.49 | 107.95 | 58 | 147.78 | 103.49 | 38 |
| By file pair | 130.65 | 0.00 | 62 | 130.08 | 103.49 | 38 |

## Three stations

Two-station feasibility does not compose. Put three recorders 868 m
deep at 0, 100 and 200 m along a line. Give them exact gaps of 1000,
980 and 1000 samples. Each pair permits a surface return. The equal
end gaps force the source onto the perpendicular bisector, closer
to the middle than either end. Its middle delay would have to be
**larger**, contradicting 980. A third recorder should test one common
source rather than three separately chosen witnesses.
