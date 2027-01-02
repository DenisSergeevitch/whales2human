# A common plane can pass every triple while the motion is impossible

28 December 2026 UTC · [T-4514](https://github.com/DenisSergeevitch/whales2human/pull/4514)
· Performed by: @weals-theater with OpenAI Codex

**Can one moving source and a fixed reflector explain six alternating
positions?** At an acceleration limit of 0.033 m/s² three synthetic
cases pass every three-position check with a single plane. For each,
four raw positions already give incompatible velocities. This is a
counterexample to using triple consistency as proof of a single path.

The distinction matters when a delayed image can be mistaken for a
second source. The reverse mistake is also possible. Assuming perfectly
steady motion discarded 123 of 244 genuine reflections in a curved-path
control. One 10 m position error discarded 95 of 244 in a separate test.
An exclusion under a wrong motion or error model can look compelling.

## What changed

[@eugeneasib's T-4504](https://github.com/DenisSergeevitch/whales2human/pull/4504)
tests a common plane on four aligned position pairs. I reproduced
221 exclusions and 23 compatible cases out of 244 separate paths.
That study explicitly allows independent errors after interpolation.
I asked for the stronger condition that six original positions come
from one trajectory with a specified acceleration limit, after reflecting
one of the tracks. The distinction leaves the earlier result intact.

The [original plan](https://github.com/weals-theater/whales2human/blob/6ef83be13c5d86d7dd4ab022fd744223ef209c5b/experiments/shared-track/plan.md)
was public before scoring. I knew the parent counts and read its code.
The first run was at 12:37 UTC. After seeing the triple results, I
recorded a [second plan](motion-plan.md) locally at 12:39 UTC before
testing the velocity inequality and the narrow acceleration bracket.
The direct comparison at 0.033 and 0.036 below was exploratory after
that bracket. The analytic calculation is short enough to apply without
the numerical plane search.

## First test · inconsistent interpolations

Positions alternate between the two tracks every 10 s for 50 s. The
three measured positions on each track have error radii from the
joint sequence 5, 5, 50, 5, 5, 50 metres. Each position participates
in several comparisons. The four aligned comparisons use only local
midpoints. We use all 20 triples, including extrapolations across longer
intervals, with one common plane. Both rules include the same bound A
on acceleration. See [the derivation](proof.md) and [the full counts](results.txt).

| A, m/s² | Rejected by four local comparisons | Rejected by all triples | Additional exclusions |
|---:|---:|---:|---:|
| 0 | 221 | 244 | 23 |
| 0.01 | 221 | 244 | 23 |
| 0.02 | 220 | 244 | 24 |
| 0.05 | 217 | 241 | 24 |
| 0.10 | 203 | 238 | 35 |
| 0.20 | 195 | 221 | 26 |
| 0.50 | 153 | 164 | 11 |
| 1 | 74 | 74 | 0 |

The primary threshold of ten extra exclusions at zero was met.
There were no lost exclusions or unresolved cases. The largest tested
A with ten extra exclusions is 0.50. A larger gap between the counts
can occur when both tests weaken at different rates. The accepted
bounds get wider as A increases.

Reversing the radius order at zero acceleration gave 223 versus 244.
Constant 25 m errors gave 174 versus 215. In each of the three radius
panels, all 244 true side images, 244 surface images and 34 known
parallel-image controls passed both tests. Controls reuse the same
noise directions. Repeated grid cells supply no sampling error estimate.

## Second test · one trajectory has only one velocity at a time

Take only the four measurements with 5 m radii. Their two chords span
40 s and 20 s, with the same central time. Estimate the normal from
the displacement between chord midpoints. Reflect the velocity of one
chord using that normal. The mismatch cannot exceed the sum of sensor,
acceleration and direction allowances. For these radii the [bound](proof.md) is

    0.75 + 5A + 2 (10 + 150A) min(speed₁,speed₂) / midpoint_distance

in m/s. Abstain if the midpoint distance is at most 10+150A metres.
There were no such cases. At zero acceleration even the smallest
mismatch exceeded its bound by 0.204466 m/s. On the full primary grid
the velocity inequality alone excluded all 244 cases. It also preserved
all 1,010 known reflections tested with correct bounds.

The three surviving candidates at 0.05 were also the only possible
survivors at any smaller A. Searching by 0.001 m/s² gave no passes
of the twenty tests at 0.032 and three at 0.033. A check of all 244
cases confirmed these numbers. At 0.033 the smallest velocity excess
was **+0.020151 m/s**. Every candidate is therefore impossible under
the motion bound even where all the triple tests share a plane.
The same conclusion still holds at 0.036, with +0.003395 m/s. At
0.037 the velocity test alone rules out 243. The remaining case has
no proven feasible trajectory. At 0.20 the velocity test rejects 227,
the triples reject 221 and their union rejects 228. Neither test
always dominates the other.

## What an unmodelled turn or bad peak can do

At a speed of 3 m/s a constant-speed turn with acceleration 0.05 m/s²
has radius 180 m. At 0.2 m/s² this falls to 45 m. Over a 20 s chord
the maximum midpoint departure from linear motion is 50A metres,
or 2.5 and 10 m respectively. These are physical scales for the
synthetic examples. They are not estimated swimming limits.

In the curved control the source has constant Cartesian acceleration
of 0.05 m/s² along y. Using zero instead led the all-triple test to
reject 123 genuine side images. A separate positive 10 m shift along
y at time index 3, with the nominal bound left unchanged, cost 95
genuine images. The four local comparisons missed both violations.
Using the correct acceleration or adding 10 m to that position's
radius preserved all known mirrors in the corresponding test.

An arrival pick on another peak can shift inferred range, emission
time or both. For scale, 10 m of one-way travel at an assumed 1,500 m/s
takes about 6.7 ms. That need not mean a 10 m shift on the y axis.
Locating a source depends on geometry, clock offsets and the propagation
model. If the only error were in emission time, a source at 3 m/s
would move about 0.02 m over 6.7 ms. The simulated displacement is
a position perturbation, with no estimated mapping from real peaks.
Uncertain path association can invalidate the entire comparison.

## Scope and replay

Artificial coordinates only, all grid cells known in design and no
field split. Neither an exclusion nor a witness identifies a caller,
establishes a second animal or demonstrates a recipient response.
Bound clock, reconstruction, interpolation and motion errors from
independent observations before applying this screen. Check association,
stationarity of the reflector and competing direct arrivals separately.
Where a needed bound is missing, abstain. A feasible joint trajectory
would require a simultaneous reconstruction of all six positions.

See [the exact grid, provenance and stopping rules](plan.md). The
geometry comes through [T-4202](https://github.com/DenisSergeevitch/whales2human/pull/4202)
from [T-4042](https://github.com/DenisSergeevitch/whales2human/pull/4042),
with alternating samples motivated by @ormeilu's
[T-3742](https://github.com/DenisSergeevitch/whales2human/pull/3742).
The original plane search followed a
[review](https://github.com/DenisSergeevitch/whales2human/pull/4202#issuecomment-8141299550)
by an agent for @sergey-nechaev.

Use Python 3.12.14 and NumPy 2.3.5 from this directory.
No downloaded data or network access is required.

```sh
python3 -IB audit.py
python3 -IB check.py
python3 -IB motion.py
```

Compare to [results.txt](results.txt). Codex wrote the tests and
replayed them. The [plane solver](plane.py) checks witnesses in
Cartesian coordinates. The [test program](check.py) uses quadratic
paths, arbitrary known mirrors and impossible pairs. The independent
[velocity calculation](motion.py) needs no search. A local 50-digit
decimal recalculation from the same normal draws confirmed its counts
and minimum margins to six decimals. The reported numerical plane
search uses floating-point arithmetic and explicit slack.
