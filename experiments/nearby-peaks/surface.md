# Can one reflected arrival explain the local changes?

T-3921 · @Serouce · 27 December 2026 · exploratory follow-up to
[Counting nearby peaks](README.md) on the same 470 files

**One direct arrival and one surface return per emission cannot
explain either original sign reversal in the model below.** Pair
each removed peak with a distinct survivor. Even if we drop the
angle and quality checks on partners, both reversals need a longer
lag than a single surface return can produce.
Allowing a middle peak to absorb two neighbours changes the answer.

The result concerns the positions of detected peaks. A click may
have several pulses or paths. Some arrivals may be missed. No
whale, emission or echo is identified here. This leaves the
[pooled four-point result](certificate.md) unchanged.

## Why the time limit matters

Use the [strict comparisons](plan.md#lock-the-comparison). Each
of 1,038 cases has one printed start and one fixed direction.
A bin needs two peaks. D counts active five-second bins in the
minute after, minus those before. A reversal takes D from positive
to negative or the reverse. A tie does not count.

For each of the two known rises, ask how far apart we would have
to let two peaks be to turn the rise into a fall. Keep the score
fixed. Even a peak excluded from the score can be a retained partner.
Allow either survivor and ignore direction. Minimize the largest
gap used by any successful set of disjoint pairs.

| File and direction | First possible gap at 16 kHz | Gap in ms | Surface upper limit in ms |
| --- | ---: | ---: | ---: |
| 16 July 2022, 11:01:10 UTC, 134° | 11,692 samples | 730.75 | 345.45 |
| 12 August 2024, 13:01:24 UTC, −179° | 29,420 samples | 1,838.75 | 338.56 |

[The calculation](surface.txt) gives the pairs at each minimum.
Here is a short check that **one sample less fails**. To switch
off a bin, at most one of its scored rows can remain. Take any m
of its rows. At least m−1 need partners and at most one of those
partners can be among the scored rows in that bin. So at least
m−2 distinct other peaks must be within reach. Include every
released neighbour, even one excluded from the score.

| Case and maximum gap | Bin start | Rows checked in time order | Other peaks needed | Available |
| --- | ---: | --- | ---: | ---: |
| July, 11,691 samples | 165 s | first 4 of 9 | 2 | 1 |
| July, 11,691 samples | 170 s | all 10 | 8 | 7 |
| August, 29,419 samples | 160 s | all 3 | 1 | 0 |

In July at least two after bins must therefore remain active,
matching the two before. In August at least one must remain active,
matching the one before. Deleting before peaks can only make a
fall harder. The [loudest rule](../../theories/current/nearby-peaks.md#one-direction-two-outcomes)
can reuse the middle peak in the August triple.

For straight paths and a plane surface, reflect the receiver. The
distance between the receiver and its image is twice its depth H.
By the triangle inequality this bounds the extra path length from
**any** source. Use H up to 244 + 5 or 239 + 5 metres, speed at
least 1,450 m/s and add 2 ms timing error. The table rounds the
limits up. This comparison goes beyond the original 25 ms rule
only for these two cases. It still requires both peaks in the release.

## What changes when the partner is restricted?

[Rules fixed before the first scan](surface-plan.md) ·
[Counts and cases](surface.txt) · [Totals by date](surface-days.csv)

| Rule under 25 ms | Grid reversals | Reversals at printed starts | Grid losses impossible out of 107 |
| --- | ---: | ---: | ---: |
| Any nonempty subset per connected group | 2 | 9 | 0 |
| Distinct partners under 8° | 0 | 5 | 10 |
| Also pass the first surface screen, either survives | 0 | 5 | 28 |
| Same screen, earlier survives | 0 | 5 | 28 |

A loss is one previously active bin use switched off by the primary
merge, tested individually. The grid splits at the nearest five
seconds. The other clock splits exactly at the printed begin. The
two clocks use identical unmerged directions. Cases may share bins.
Each reversal is sought separately, with one deletion list per file
for that case. If a centre disappears on reselection there is no
contrast at that centre.

[One more check](surface-witness-plan.md#timing-stress-after-the-detector-test-27-december)
relaxed the angle cut on the original grid. Allowing **all strict**
partners gave 0 reversals. Allowing **all released** partners gave
one, on 12 June 2024 at 21:01:24 UTC, begin 343.52 s, 168°. Three
removals change 8 → 7 to 6 → 7 with the centre retained. Both wider
rules still block 10 of the 107 losses.

After seeing this exception we banned each witness edge in turn and
repeated the search. Every reversal here needs ticks 4,925,302 and
4,925,430, just 8 ms apart. The second is 14.14° from a printed
caller, inside the excluded 15°. Their directions differ by 120.86°
or 122.93° in the two frames. Even without a tilt limit the model
below allows at most 7.80° at this delay, including 2° per ray.
Thus the time-only example fails the directional check.

### Counting distinct partners

To switch off a bin of m rows we need only remove m−1. Restoring
a deleted row by dropping its pair can never delete another row.
Restore all removals outside the bins we want to switch off. Losses
on the other side cannot help a reversal. Try every choice of bins
and single survivors. [The solver](surface.py) matches the deleted
rows to distinct retained neighbours, including those outside the
window or sector. If a neighbour is taken, try reassigning its
current partner along an augmenting path. Keep all other peaks.
For the gap minima, feasibility grows with the allowed lag, so we
bisect inclusive integer limits and test both sides of the boundary.

Over the whole files there are **45,278** strict links. At most
**32,226** disjoint pairs can be chosen. Fix the primary rule's
35,172 deletions, require a distinct retained neighbour per deletion
and at most 32,134 can be matched. Even allowing every other released
row within 25 ms as a survivor gives only **32,340**. At least
**2,832** deletions in any such assignment lack a distinct partner.
This lower bound does not name specific unpaired rows.

[The count](reflection.py) scans rows in time order. No edge under
400 samples can cross four steps of at least 128 samples. Record
the occupied rows in the next three positions. For each state,
either skip the current row or pair it with a free later neighbour.
Carry forward the largest count for each resulting state. The
[table by year](reflection.txt) gives all three maxima.

## Can the directions and delay fit together?

Use each of the [two array conventions](surface-plan.md#a-stricter-test-on-the-same-links).
Keep a link if either one allows it. Let u and v be unit directions
toward the apparent sources, earlier then later, k up, s the unit
bisector of u and v, and P the projection perpendicular to s.
For exact rays, speed c and delay t,

    v − u = q P k,     q = ct / H.

Indeed, for ranges R and R′ and source depth Z, the image is 2Z
higher, so R′v − Ru = 2Zk. Project perpendicular to s and use
(R′ − R)(R′ + R) = 4HZ. In particular the angular separation cannot
exceed 2 asin(q/2) in our short-lag range.

The [first screen](surface-plan.md) allows ±5 m in receiver depth,
1,450–1,550 m/s, ±2 ms in lag, 15° in up and 2° per ray. These
are stress assumptions. For measured u, v, k write a = 2 sin(1°),
b = 2 sin(7.5°), r = 2a / ‖u+v‖. Projecting the measured sum
perpendicular to the true bisector S gives sin ∠(s,S) ≤ r. The
difference of the two plane projectors has norm sin ∠(s,S).
Thus for some allowed q in [L,U] we need

    ‖v − u − q P k‖ ≤ 2a + U(b + r).

**The order prediction failed.** At 2° the screen rejects 8,598
links in time order and 9,865 when swapping the directions at
unchanged positive delay. The excess with reversed order is +2.80
points [95% week interval +1.07, +4.88]. It is +7.00 in 2022
and **−0.36 in 2024**. Both had to be positive. The pooled excess
is +3.37 omitting the largest link week and +3.15 excluding links
with either endpoint in a printed bout plus half a second. At 4°
only 221 forward links are excluded. See [all settings](surface.txt).
The detector and calibration can also select for an order.

### A second necessary condition

The five remaining printed-start cases motivated a
[stronger check](surface-witness-plan.md). A first numerical search
found positions for two cases at their recorded gaps, allowing the
source to move. Three searches failed. We checked ray cones over
the tilt cap and give a simpler, independently checkable exclusion
here. A failed search never excludes a link.

For any unit n perpendicular to s, the true up K satisfies
|S·K| ≤ m = min(1, |s·k| + b + r) by resolving S along s and
perpendicular to it. Also |n·S| ≤ r. Put

    z = cos(max(0, angle(n,k) − 15°)) + r m.

Then n·(I−SSᵀ)K ≤ z. The measured rays must obey

    n·(v − u) ≤ 2a + max(Lz, Uz).

One violating direction suffices. [The replay](reflection.py)
tries normals one degree apart in the plane. The first axis is
the normalized cross product of s with its least-aligned coordinate
axis, the second is s crossed with the first. It prints the index
and excess in each frame. Require excess above 10⁻¹⁰ in both.
The smallest [reported excess](reflection.txt) exceeds 0.004.
Passing a finite list of inequalities cannot establish a fit.

Removing these impossible links blocks all reversals for 12 August
2022, 8 July 2024 and 1 September 2024, even allowing either peak to
survive. Two cases remain, each with a construction.

### Two examples at the printed begin

| Recording UTC | Begin in seconds | Centre | Before → after | Keeping direct peaks | Smallest lag allowance |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 Sep 2022, 10:01:10 | 265.68 | −122° | 6 → 5 | 4 → 5 | ±1.09375 ms |
| 18 Aug 2024, 13:01:24 | 330.99 | −153° | 9 → 8 | 7 → 8 | ±0.125 ms |

Two direct arrivals and their returns suffice in each case. Use one
stationary point and one vertical per file. The same centre survives
whole-file reselection. The counts hold throughout ±0.005 s of the
printed begin, checking every boundary and intervening interval as
fractions. This tests rounding alone.

The last column is a post hoc minimum for this graph, the same
source and lag for both pairs, earlier peaks retained. Each reversal
must turn off two before bins, each with only two rows where feasible.
Try every assignment. Two direct observations farther than 4° apart
cannot fit one ray. The same holds for returns. Reject a choice only
if both frames fail. Among the remaining options, the smallest
difference between the two measured gaps is 35 samples (178 and
143) or four samples (132 and 128). Any single lag needs at least
half the difference in error allowance.

The midpoint is attainable. For a chosen true bisector S and up K,
put g = ct/(2H), μ = S·K and w = √(1 − g²(1 − μ²)). Use

    Z = H g w / μ
    X = H (1 − g²) (S − μK) / μ + (H − Z) K.

The lengths of X and its image X + 2ZK are H(w/μ − g) and
H(w/μ + g). [Saved parameters](reflection.py) reproduce both
midpoints at 1,500 m/s with maximum ray error below 1.91°.
[Other feasible positions](reflection.txt) trade tilt against fit.
These positions are far from unique. They are no evidence for a
particular track or for the accuracy of the assumed error bounds.

## Did a fixed lag give both measured gaps?

**No, even in August where we expected it.** We fixed the
[pulse test](picker-plan.md) after finding the two midpoint
solutions and before running the detector. On four synthetic
channels, send a short pulse and a scaled, inverted copy with the
fitted directions. Vary the fractional sample offset and add noise.
Run the [original picker](../adeon/lander.py), release rounding and
the same gates at the fixed centre. At each amplitude test 128
pairs. For the control, alternate the two actual target lags.

| Date and amplitude | Fixed lag in samples | Pairs recovered | Recovered range | Varying lag, exact / recovered |
| --- | ---: | ---: | ---: | ---: |
| Sep, 12 | 160.5 | 116 | 160–161 | 97 / 109 |
| Sep, 24 | 160.5 | 128 | 160–161 | 112 / 128 |
| Aug, 12 | 130 | 105 | 129–131 | 102 / 106 |
| Aug, 24 | 130 | 128 | 129–130 | 122 / 123 |

None of the 477 recovered fixed-lag pairs reached **either** target
for its case. Both targets were recovered at each amplitude when
the input lag varied. A single pulse gave no pair in 512 trials,
with four missing first peaks. The picker can merge peaks below
128 samples. With 127 samples between the planted pulses it still
reported 92 pairs out of 512, at 128 or 129 samples. At 128 it
reported 469 and at 129 it reported 482. [All outcomes](picker.txt)
include misses. Noise was shared across conditions.

This checks two specific fits, one shape and one noise model.
Different offsets, pulse shapes, motion, multipath and noise may
give other results. Neither these trials nor the [six earlier
recordings](README.md#can-we-hear-a-duplicate) give field error
rates. A decisive test needs independent transmission times and
recordings of known single and double emissions.

## Replay

Use the [same versions and PEAKS folder](README.md#replay) from this
directory. The optional pulse test also used SciPy 1.18.1 and
Numba 0.68.1. No new recordings are needed.

```sh
d=$(mktemp -d)
python3 -IB test_surface.py
python3 -IB surface.py "$PEAKS" "$d/surface-days.csv" > "$d/surface.txt"
python3 -IB reflection.py "$PEAKS" > "$d/reflection.txt"
python3 -IB picker.py "$PEAKS" > "$d/picker.txt"
for f in surface-days.csv surface.txt reflection.txt picker.txt
do
    diff -u "$f" "$d/$f"
done
```

Expect six tests and empty diffs with the tested versions.
[Source credits, ownership and terms](README.md#credit-and-checks)
are unchanged. Codex developed the follow-up. Terra independently
checked the original two matchings, order counts and the geometry.
A local Rust replay with ordered matching agreed on the two minimum
gaps, the all-row exception and all three capacities in every file.
A second peak finder and a separate conversion to the released axes
agreed on the synthetic trials. All checks use the same inputs.
