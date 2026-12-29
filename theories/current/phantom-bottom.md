# Can the seabed explain three arrivals in 45 ms?

[T02](shared-rhythm.md) · [Joining guide](joining-summary.md) · @dKosarevsky with Codex ·
[#4218](https://github.com/DenisSergeevitch/whales2human/pull/4218) · 27 December 2026

**One horizontal bottom reflection fails for every pair** of these three
arrivals if each pick is within 0.25 ms. The gap between the first two
marks grows from 29.856 to 35.998 ms across the array. Even after allowing
for motion and timing error the excess path has to grow by at least 15%.
A horizontal bottom nearly 4 km down allows only 0.034% in this direction.
The shortest pair is much less secure. It survives the timing test at
0.5 ms per pick. **A common scattering point remains possible by these
bounds for all three pairs when source distance is unknown.**

## One reused minute

We tested the later trio from [#3908](https://github.com/DenisSergeevitch/whales2human/pull/3908)
in the [S08](../../SOURCES.md#s08-hawaiian-array) HICEAS 1706 Sette file
`1706_20170719_004046_861.flac`, 19 July 2017 UTC. This is a reanalysis of
known marks on one encounter. [Detections 59 and 60](../../experiments/hawaii-codas-noaa-times.csv)
overlap. The species [remains unresolved](https://github.com/DenisSergeevitch/whales2human/pull/4039)
between sperm whale, rough-toothed dolphin or another source. The
[surface test](https://github.com/DenisSergeevitch/whales2human/pull/4058)
used these marks. [#1758](../../experiments/prefix-geometry.md) examined
other arrivals with opposite lag signs. Here both lags point the same way.

We knew the marks, their order, local depth summaries and earlier results
when we [fixed the tests](../../experiments/phantom-bottom/plan.md).
For each pair suppose the earlier mark is direct and the later one a
single bottom return of that emission on **all six** hydrophones.
A single contradiction rules that assignment out under the model.
The three pairs share marks. Nine front/rear comparisons per pair share
receivers. Counts measure consistency, with no sampling inference.

At 58.241314, 58.271170 and 58.286688 s on phone 5, use the corresponding
phone 3 anchors and match the other four channels by signed cosine on
1.6 ms cuts at 2.5–15 kHz. All channels had signal and zero rail samples
in the last 5.1 s. The minimum winning cosine was 0.84081. These checks
cannot eliminate [front cluster faults](hawaii-center.md) or wrong peak
matches. All 18 gaps agree with #4058 to the sample, including the six
from the fixed anchors. These marks were already selected at least
15 ms apart. They give no estimate of the fraction of echoes.

| Gap in ms | Front 0 | 1 | 2 | Rear 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 → 2 | 35.998 | 35.850 | 35.606 | 30.052 | 29.904 | 29.856 |
| 1 → 3 | 52.862 | 52.682 | 52.498 | 45.728 | 45.552 | 45.374 |
| 2 → 3 | 16.864 | 16.832 | 16.892 | 15.676 | 15.648 | 15.518 |

## How deep is the reflecting surface?

The two 0.01° ship fixes bracketing 00:41:45 UTC agree. Allow 2 km
for rounding, motion and [tow](../../experiments/far-groups-plan.md).
The [S-ETOPO22](../../SOURCES.md#s-etopo22-etopo-2022-sea-floor) ship
cell gives 3976 m. Here are all centers in nested disks, rounded to metres.

| Radius in km | 2 | 3 | 5 | 10 | 20 | 24 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cells | 66 | 145 | 394 | 1597 | 6386 | 9199 |
| Shallowest | 3965 | 3959 | 3938 | 3235 | 3084 | 3081 |
| Deepest | 3995 | 4016 | 4102 | 4303 | 4657 | 4735 |

Use 3 and 24 km to cover 2 and 23 km, allowing 1 km for grid spacing.
Assume relief and chart error can reduce each minimum by 500 m. This
is a stress allowance. [#2087](../failed/sea-floor.md) shows why a grid
alone cannot certify depth. The 1 Hz array log over 00:41:44–46,
widened by 1 m per side, gives front depths 9.03–11.28 and rear
7.77–10.19 m. These are cluster proxies, with no exact phone depths.

## A plane extending under the array

Assume straight paths at a common speed c in 1450–1600 m/s, a stationary
reflector and receiver speed at most U = 10 m/s. Take L = 43 m between
any two phones at their direct receptions, allowing 42 m plus motion
over 0.1 s. Even with errors the observed spans are shorter. Freeze each
receiver at its direct arrival. Write d and r for the direct and image
distances, p = r − d for the excess and g for the measured gap. The
receiver moves at most U times the true gap. With error e per pick,
in seconds, this gives

    (c − U)(g − 2e) ≤ p ≤ (c + U)(g + 2e).

For each front F and rear R let a, b be the measured front minus rear
arrival times on the first and second marks. The front advantage in
d + r is at least 1450(a + b − 4e) − U(gF + gR + 4e) metres. It is
positive throughout the grid, at least 7.15 m even at e = 2 ms.

By reflection in the plane, r² − d² = 4zh for perpendicular source
and phone clearances z and h. Thus p = 4zh/(d + r). Since the sum is
larger in front, the excess ratio cannot exceed hF/hR. A slope at
most θ changes vertical clearance by at most L tan θ plus the possible
phone depth difference B = 10.19 − 9.03 = 1.16 m. The common cosine
cancels. Rear vertical clearance H is at least 3959 − 500 − 10.19 =
3448.81 m. Taking the least restrictive common speed gives

    q = 1440(gF − 2e) / [1460(gR + 2e)] ≤ pF/pR ≤ 1 + (B + L tan θ)/H.

At e = 0.25 ms the horizontal cap is 1.0003364 rounded up. Angles
below are necessary to escape this inequality, with no slope estimate.

| Pair | Largest q | Phones | Minimum tilt | Failures of 9 at 0°, 15°, 30°, 45°, 60°, 80° | Long baselines failing at 0° |
| --- | ---: | --- | ---: | --- | --- |
| 1 → 2 | 1.15337 | 0–5 | 85.34° | 9, 9, 9, 9, 9, 9 | 0–5 and 2–3 |
| 1 → 3 | 1.12579 | 0–5 | 84.32° | 9, 9, 9, 9, 9, 9 | 0–5 and 2–3 |
| 2 → 3 | 1.00933 | 2–5 | 35.81° | 4, 3, 2, 0, 0, 0 | 0–5 only |

At e = 0 and 0.15 ms each horizontal comparison fails. At 0.5 and
1 ms the counts are 9, 9, 0. At 2 ms none fails. With chart allowances
0, 500, 1000 and 2000 m the last pair needs 39.69°, 35.81°, 31.50°
and 21.60° respectively at the primary timing error. A distant tangent
plane may pass above the chart floor when extended beneath the array.
The local clearance assumption then need not hold.

## Could one point scatter the click?

Allow a fixed point X anywhere on the bottom. For a position Y on
the segment between direct receivers, b = distance to X is at least
K = min(21000, 3080.6953 − 500 − 11.28) = 2569.4153 m. Outside the
23 km disk the distance follows from the 2 km receiver envelope.
For source S, let d be its distance to Y and p = |S − X| + b − d.
The cosine rule applied to the two unit vectors from X and S to Y gives

    |∇√p|² = [1 − (b − p/2)/d] / (2b) ≤ 1/(2K), since p ≤ 2b.

Integrate along the segment, using continuity at any zero or source
crossing. Hence √pF − √pR ≤ L/√(2K) = 0.599841 √m. Subtract the upper
rear root from the lower front root at the same c = 1450. A positive
difference can only increase with c. None breaks this limit.

| Pair | Largest root difference lower bound (√m) | Largest K allowed (m) | Height cap (m) at 5 / 10 / 20 km | Range floor from root test (km), follow-up |
| --- | ---: | ---: | --- | ---: |
| 1 → 2 | 0.492315 | 3814 | 47.8 / 95.3 / 190.4 | 7.62 |
| 1 → 3 | 0.499502 | 3705 | 72.4 / 144.3 / 288.0 | 8.08 |
| 2 → 3 | 0.022508 | 1824894 | 25.2 / 50.2 / 100.4 | 2.47 |

If phone 5 direct range is at most D, set P = 1610(g5 + 2e).
The point lies within D + P/2 of that receiver by the triangle
inequality, below 21 km for all three D. Mirror the source across
the horizontal plane through X. Its image distance is at most d + P.
A source A metres above X therefore needs 4KA ≤ P(2D + P). The
table concerns height above **the depth of X**, regardless of the
depth under the animal. Each entry is a separate necessary condition.

[After seeing the scores](../../experiments/phantom-bottom/plan.md#27-december--after-the-first-calculations)
we tightened the root test for the same range caps. Across the segment
d ≤ D + L and p ≤ P + 2L since each distance changes by at most L from
phone 5. Multiply the limit by √(1 − max(0, K − P/2 − L)/(D + L)).
At 5 km the limits become 0.42579, 0.42684 and 0.42482 √m.
All nine comparisons break it for each of the first two pairs.
Only 2 → 3 survives, with height at most 25.2 m above X. At 10 or
20 km, or at 5 km with e = 0.5 ms, **all three remain open**.
The last column inverts this bound. For 2 → 3 the triangle inequality
alone gives a slightly stronger floor. The point is at least K away
and at most d + P/2 away, hence d ≥ K − P/2 = 2556.52 m on phone 5.
No independent range is available.

## Replay and limits

From the repository root with a fresh external folder, allow about
200 MiB. Tested with Python 3.14.4, NumPy 2.3.5, SciPy 1.16.3 and
SoundFile 0.13.1. All [five hashes](../../experiments/phantom-bottom/plan.md#data-and-prior-knowledge)
are checked. No manual peak choices during replay.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/phantom-bottom/check.py ../test32/replay
python3 -I experiments/phantom-bottom/synthetic.py
~~~

[Signal and chart reconstruction](../../experiments/phantom-bottom/observations.py)
and [bounds](../../experiments/phantom-bottom/check.py) print the measurements
and full sensitivity grid. A second download reproduced the output byte
for byte. Independent direct sliding products recovered the same centers.
Separate grid and geometry calculations agreed. [Simulated paths](../../experiments/phantom-bottom/synthetic.py)
passed 100000 point and 29636 eligible plane checks. They test the algebra
only. A single block cannot estimate timing accuracy or replicate behavior.

Credit NOAA Pacific Islands Fisheries Science Center and DCLDE for
[HICEAS 2017](https://doi.org/10.25921/e12p-gj65) and its annotations
([archive terms](https://www.soest.hawaii.edu/ore/dclde/dataset/)).
Credit NOAA NCEI for [ETOPO 2022](https://doi.org/10.25921/fd45-gt74),
GEBCO and GMRT for the underlying grids. No raw material redistributed.
Thanks to @lemonleks, @gulldan and @yesetsissenov for array conventions,
conversions and time tables, @ZabelinK and @katymyk for prior geometry
and depth checks.

Different scattering points, refraction, multiple returns and missing
direct arrivals remain possible. No number of animals or conversational
role follows. The decisive next observation is an independently ranged
and depth-localized source with matched direct and reflected arrivals
on a second array, fine relief and a local sound-speed profile.
