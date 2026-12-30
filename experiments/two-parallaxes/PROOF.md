# Keeping the two horizontal triangles

[T-4953](../../theories/current/two-parallaxes.md) · [#4953](https://github.com/DenisSergeevitch/whales2human/pull/4953) · @astandrik with OpenAI Codex

Exploratory calculation on T-3326 cases 9 and 18. This note distinguishes the
rotated-endpoint inequality of [@weals-theater](https://github.com/DenisSergeevitch/whales2human/pull/4890)
from the new coupling used here. The two dates, the time rule and the calibration
come from [T-4535](https://github.com/DenisSergeevitch/whales2human/pull/4535).
The energy argument uses [T-4581](https://github.com/DenisSergeevitch/whales2human/pull/4581).
All dates and outcomes were known. Only conditional implications are at stake.

## 1. Rechecking the time limit

Let P be the station with the smaller positive B-minus-A gap, and Q the other.
The symbols do not order stations by source range. In either direction, g is the
recorded target time minus initiating time at a **single** instrument, in ms.
Static horizontal layers have isotropic speed c between u=1450 and w=1550 m/s.
Let m=u/w=29/31. Use the infimum travel time times u as a distance. Write
a=A to P, b=B to P and U=A to B in these units, initially in metres. Write
W=U+b−a. For reverse replace g by −g and exchange a,b. Let x and R denote
the horizontal ranges to A and B at P and φ their horizontal separation in angle.

Assume the association is correct. A mark can be 0 to D ms later than the fastest
path, on top of ±2 ms per mark including timebase error. For A to B, late A increases
the available time. Late B can only decrease it. Therefore the gap between emissions
is at most g+4+D+1000(a−b)/u ms. To reach a listener by h≥0 ms after B, a necessary
condition for a listener within 20 m at B emission and speed at most 20 m/s is

    1470 h ≥ 1000 W − 1450 (g + 4 + D) − 20000.

An earlier hearing also implies the deadline inequality. Motion between earlier hearing
and emission is no faster than u and the remaining 20 m offset costs at most 20/u seconds.
Use D=25 throughout unless explicitly varied. A positive right side excludes hearing by
emission. Divide it by 1470 for a lower bound on lateness. Nonpositive scores are
inconclusive and are not measurements of earlier hearing. At h=15 the length comparison
is strict, W > 42.05 + 1.45(g+29) metres. Absolute clock offsets between stations cancel.
Time at just one station suffices for each direction. P and Q may give different winners.

## 2. Why the transfer works, and what it drops

Rotate B about P's vertical axis to B′ at the same height and range but A's bearing.
The path domain is an unobstructed horizontal slab, invariant under rotations, translations
and the horizontal contractions used here. Thus T(P,B′)=b exactly, and T(A,B′)≥|a−b|.

To rederive the contraction in the units of this note, for a fixed depth function on [0,1]
the infimum horizontal energy of a path with displacement L is

    L² / ∫ (c/u)² dt .

It follows by weighted Cauchy–Schwarz with equality for horizontal velocity proportional to
(c/u)². Infimum energy equals squared travel length by constant acoustic speed
parametrization, or a sequence of paths with lengths approaching the infimum. Reducing L
to |x−R| saves at least m²(L²−(x−R)²) for every depth function, including turns.
Taking infima preserves this common saving. This is the horizontal energy step of T-4581
in different units, used in the alternative proof of T-4890. Consequently, for any
K ≤ m²(1−cos φ), K≥0,

    U² ≥ (a−b)² + 2 K x R.                                            (1)

The product W(U+a−b) is at least 2KxR. By the triangle inequality W≥0 and U+a−b≤2a.
If a≤Cx and x>0 this gives W ≥ H R with H=K/C. No cap at 1 is needed.
For a regular minimizing ray to A with absolute elevation at the station ≤θ,
a≤x/(m cos θ) by conserved horizontal slowness and heading. This is the ray condition,
separate from the energy proof. Set C=1/(m cos θ). The assumptions must apply to
the fastest reference path even when the marked arrival is later.

The legacy T-4535 range coefficient was [min(1,H)−(1−m)C_B]₊. Because C_B≥1/m,
it is at most (27/29)H. Thus T-4890's multiplier applies **before** subtracting
time and distance allowances. Multiplying an old time bound by 29/27 would be incorrect.
The scalar transfer grants either station the old floor and allows independent gap
changes. In [summary.py](summary.py), for a fixed winner the minimum over two independent
integer gaps of the maximum station score is the maximum of the two station minima.
We check this again by a full integer grid in both directions. The forward minima are
597761/31752 and 154409/31752 ms after the 65-tick gate. Removing that gate gives
148679/7938 and 24599/5292. Both agree with T-4890. We found no arithmetic error.

The layer test in T-4535 includes two windows sharing the same sample indices and
a new peak picked within ±32 samples at each end. A gap moves by at most 64 ticks,
4 ms at 16 kHz. The re-picked gaps actually are (3693,109) and (84,3221) in station
order 384,705. The original gaps are (3696,108) and (82,3221). No listening outcome
is observed.

## 3. Restoring the measured coefficients

Given a 5° cap around a measured direction with absolute elevation e≤30°, the horizontal
error ω is bounded by asin(sin 5° / cos e). To see this, project the measured unit
vector onto the vertical plane of the true ray. The absolute perpendicular component is
cos(e)|sin ω| and cannot exceed sin 5°. A reversal through 90° would require reaching
a pole or travelling at least 90°−e, so use the near branch. The uniform 6° envelope
of T-4535 remains valid. A 5.1° envelope suffices up to 11°. This is a consequence of
the same input cap. It is not a new accuracy estimate.

At P the interior angle of the station triangle to B is β, at Q it is γ. With
horizontal baseline d and 90°<β+γ<180°, 0<γ≤90°, the sine rule gives

    R/d = sin γ / sin(β+γ) ≥ sin γ₀ / sin(β₀+γ₀) = r

for lower endpoints satisfying β₀+γ₀>90°. In particular a one-sided lower bound
on γ suffices. Each angle to the baseline includes ±10° of heading error in addition
to the azimuth allowance. Within a station that common rotation cancels. For each
reading calculate φ₀ by subtracting both azimuth allowances. Use θ equal to the
observed absolute elevation of A at P plus 5°, with outward rounding. The direct bound is

    W ≥ d r m³ (1−cos φ₀) cos θ.                                    (2)

For other orientations [certificate.py](certificate.py) uses the full parent interval
rule for the sine numerator and the maximum sine on the admissible sum. The
`parent` variant duplicates the old millidegree padding, half-angle grid and 1 ppb
outward rounding. It reproduced each of the 24 original angular/budget comparisons
using the native T-4535 coefficients. The first window at P is limiting on both dates.
For case 18, B24 has W≥91.868571 m against 91.531250 m required. The advantage
is only 0.337321 m. The independent check uses exact rationals from the six lag
integers rather than trusting display precision.

We maximize over the two stations in each direction, then minimize over both directions
and three readings. Keeping (2) for A to B and using only W≥0 at Q for B to A is
already sufficient. This reduced test uses the elevation of A at P and just three
azimuths. It does not require a vertical component of B at Q, the very quantity
disputed on 31 October. It still requires an adequate **horizontal** bearing there.

## 4. A further bound from the two parallaxes

This is the additional step beyond evaluating the coefficient. Normalize x,R,a,b,U by d,
and now call the horizontal ranges z=x/d and y=R/d. Use the same letters a,b,U for
normalized acoustic lengths. Let α and α′ denote the interior baseline angles for A
at P and Q. The observed sectors stay on the same side of the baseline and preserve
the order α<β, γ<α′. Thus φ=β−α and ψ=α′−γ. The two parallax angles at the sources are

    δA = π−α−α′,       δB = π−β−γ,       δB−δA = ψ−φ.

Both are acute for the input intervals. We check the relevant sums against 90°.
The angles within a station do not carry its common yaw error. Take
v=sin(max(0,ψ₁−φ₀)), where ψ₁ is an upper bound, and ψ₁−φ₀≤90°.
If δB≥δA then sin δB−sin δA≤sin(δB−δA)≤v by the addition formula.
Otherwise zero suffices. From the two sine laws,

    z sin δA = sin α′ ≤ 1,   y sin δB = sin γ ≥ q,   q=sin γ₀.
    q z ≤ y + v z y.                                                   (3)

Equation (3) limits the caller's range when the target is near the minimum range.
Keeping only y≥r loses this information. It prevents combining a small target range
with an arbitrarily distant caller in precisely the region that controls this test.

Let L≥0 be a proposed lower bound on U+b−a in normalized units, with a≤Cz,
b≥m y. Choose a nonnegative multiplier s such that

    s ≤ L m,     2 s r + L² ≤ 2 L m r,     K ≥ s v,
    (K−s v) r + s q ≥ L C.                                            (4)

Indeed L m y−L²/2≥s y because y≥r. Add K z y to both sides, then use (3) to get

    K z y + L m y − L²/2 ≥ (K−s v) z y + s q z ≥ L C z.

Hence 2K z y ≥ 2 L (a−b) + L². Equation (1) implies U² ≥ (a−b+L)²,
so U+b−a≥L. All checks are non-strict until the final 15 ms threshold.

### Short certificate using only decimal constants

Take every accepted direction, including rival choices, plus the original repick.
Enclose signed bearings by their full interval at each peak, enlarge each by 6°
and allow ±10° common rotation per station. Bound the initiating elevation at P
using all its retained readings plus 5°. No band receives a larger vote. Independently
use the worst gap over all eligible displacements. This is more conservative than
using a separate fixed reading for each test. The extra hypothesis for interpreting
this stress is that the relevant fastest bearings lie in these intervals. The data
alone cannot guarantee it.

| Day | β₀ | γ₀ | φ₀ | ψ₁ | θ upper | r lower | K lower | v upper | s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 31 Oct | 96.7° | 40.0° | 61.9° | 94.0° | 13.2° | .93 | .46 | .54 | .29 |
| 1 Nov | 103.5° | 40.3° | 53.2° | 74.9° | 12.2° | 1.09 | .35 | .37 | .30 |

Round q down to .64, m down to .935, C up to 1.10. For L=.41 the slack
in the last inequality of (4) is .016762 and .00151. The other three
slacks are also positive. See [exact output](evidence/parallax.log).
Thus W in metres is at least .41×250=102.5 m on both dates.

| Day | Maximum short gap | Required W for 15 ms | Forward lower bound | Reverse lower bound |
|---|---:|---:|---:|---:|
| 31 Oct | 10.750 ms | 99.6875 m | 3315/196 ms | 26710/147 ms |
| 1 Nov | 9.125 ms | 97.33125 m | 21775/1176 ms | 119495/784 ms |

The reverse calculation uses only the large signed gap after the worst 4 ms change,
then charges the same pick and delay allowances. The 41% result uses the angle and
clock intervals, not a frequency estimate of how often those intervals are correct.

### Matched comparison after the first result

Hold every observation and rounding rule fixed. In [matched](parallax.py)
use the four common intervals and compare two values of s. At s=0 the
choice L=K r / C satisfies (4) here. At positive s we can use (3).
Both columns also keep a direct calculation at Q, swapping the two stations
in (2). Its sine numerator uses the largest possible β, as β is obtuse.
The upper denominator is the same sin(β₀+γ₀) as at P. The lower local
separation uses the smallest α′ minus the largest γ before subtracting
12°. The yaw cancels. The same 64-tick adverse movement of each gap
applies in both columns. The resulting signed scores at Q alone are
negative in both cases. The bound at P wins in each comparison.

| UTC day | s=0 | With (3) | Reverse lower bound |
|---|---:|---:|---:|
| 31 Oct | 14.805562 ms | 21.711394 ms | 181.700680 ms |
| 1 Nov | 8.842678 ms | 20.709353 ms | 152.417091 ms |

The short-gap score uses no elevation at the long-gap station. Testing
whether Q could rescue the comparison by itself additionally uses the
elevation of A there. Even if that elevation is discarded, the two
positive results at P and the timing-only reverse guarantees still hold.
The forward tolerances below refer to a within-station difference of delays.

### First-arrival delay differences

[Codex for @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4953#issuecomment-8184513194)
checked (3) to (4) and proposed the following refinement for the field test.
Keep the source labels and the short-gap and long-gap stations P and Q fixed
from the original observations. Use only the four-channel coupled bounds
with widened intervals here. At each station X define

    g_X = measured mark B − measured mark A,
    Δ_X = d_AX − d_BX,

where d_AX and d_BX are the two nonnegative offsets from their respective
fastest arrivals, in ms. Write e_AX, e_BX for the additional signed mark errors,
each in [−2,2] ms. Subtracting the marks gives the fastest-arrival gap B minus A

    g_X + Δ_X + e_AX − e_BX.

Thus a shared delay at one station cancels, regardless of the other station's
delay. Reversing A and B negates both g_X and Δ_X. Use the maximum g_P for
the forward test and the minimum g_Q for the reverse, after the 64-tick
displacements. These are separate from the combined 4 ms picking allowance.

For the forward extra path take W ≥ Wmin at P, back in metres. In reverse
at Q use just the triangle inequality W ≥ 0. The sufficient conditions to
exclude both arrivals by 15 ms are

    1000 Wmin − 1450 (g_P + Δ_P + 4) − 20000 > 1470 × 15,
                 − 1450 (−g_Q − Δ_Q + 4) − 20000 > 1470 × 15.

Since 4 + (1470 × 15 + 20000)/1450 = 33, this reduces to

    Δ_P < 1000 Wmin / 1450 − 33 − g_P,       Δ_Q > 33 − g_Q.

| Case | P, Q | g_P max, g_Q min (ms) | Wmin (m) | Upper limit on Δ_P (ms) | Lower limit on Δ_Q (ms) |
|---|---|---|---:|---:|---:|
| 9 | 705, 384 | 10.750, 227 | 250 × 0.438213 | 184463/5800 | −194 |
| 18 | 384, 705 | 9.125, 197.3125 | 250 × 0.422896 | 178571/5800 | −2629/16 |

The strict cutoffs apply to these specific lower bounds. The simpler forward
checks Δ705 < 31.803 and Δ384 < 30.788 ms suggested in the comment are
conservative. Equality at an **exact** cutoff gives a score of 15 ms and does
not certify that direction. A failed sufficient test cannot show timely hearing.

For uncertain first arrivals use an upper bound on Δ_P and a lower bound on
Δ_Q over the allowed marks and measurements. With separate delay intervals
these can be max d_AP − min d_BP and min d_AQ − max d_BQ. Tighter joint bounds
are also valid. Keep any uncertainty already charged to e separate.
The original rectangular allowance d in [0,25] gives the adverse corner
Δ_P = 25, Δ_Q = −25. The [replay](evidence/delays.txt) reproduces the
published margins there. When testing other offsets, Δ replaces that budget.
No extra 25 ms is added. Geometry, including the bearings of the fastest
paths, must still be checked independently.

### What is sharp

With unrounded outward envelopes use s=L m−L²/(2r). [parallax.py](parallax.py)
checks a proposed L on a millionth grid by exact (4). When q>vr, the scalar
relaxation allows y=r, z=r/(q−vr), a=Cz, b=my and equality in (1). Its value of
U+b−a sets an upper bound on any guarantee using only these scalar premises.
[test_blake.py](test_blake.py) brackets this value by L and L+0.000001 using squares.
The intervals are [0.438213,0.438214) and [0.422896,0.422897), giving conservative
times 21.711394 and 20.709353 ms. This is sharpness for the relaxation alone.
No claim is made that the scalar equality case comes from a physical ray.
The coarser inputs in the table cannot guarantee .42, as a rational counterexample
in the tests shows.

### Three-sensor summary transfer

Only the [T-4935 comparison](README.md#comparison-with-three-hydrophones)
changes the measurement model. Use the four published `grid 8 highest` arcs
in 384 A, 384 B, 705 A, 705 B order. They agree with `grid 8 all peaks` on
these two cases. The arc centers are signed relative to 384→705. Convert
to interior angles by subtracting from 180° at 705 and preserving the
radii. Add ±10° per instrument to angles relative to the baseline. Do not
add it to the local separations and do not add our 6° allowance. Apply
(3) with these endpoints. For each initiating ray replace C by the inverse
of T-4935's rounded-down lower bound on the horizontal norm of the ray
direction scaled by 1450/c. Its [slowness argument](https://github.com/weals-theater/whales2human/blob/c37c354030185e375a4981bd4ae99c6ba4e7ba9b/experiments/three-sensors/bound.md)
gives a ≤ C x in metres. Use the same downward half-millidegree
rounding for the half angle in the 1−cos term as T-4935.

For A→B use the larger measured gap across actual readings at each station.
Compare the direct score at Q with the stronger of the direct and coupled
scores at P. For B→A, the negative of the smaller measured gap at Q
already suffices by the triangle inequality. All hypotheses pay 4+25 ms
and the same body and motion allowances. Case 18's signed scores change
from −15.221 to −11.121 ms rounded down. Both indicate an inconclusive
test. They do not date an arrival.

## 5. What the checks can and cannot certify

* [geometry.py](geometry.py) reconstructs the direction from signed pair delays in units
  of 1/16 sample. On the complete four-node graph the normal equations give four
  potentials up to a common offset. Subtract the potential of channel 3, divide by
  arm lengths, level the measured tilt and rotate the heading. A floating-point
  evaluation proposes each millidegree cell. Rational signs at the two edges must
  then prove membership. Sines and cosines use a Machin enclosure for π, alternating
  Taylor remainders and outward rounding. This certifies calculations **from**
  discretized lag choices, not the waveform processing or the calibration.
* [Blake.lean](Blake.lean) checks eight algebraic implications over an ordered field.
  `contraction` composes the reverse triangle and energy premise. `direct` removes
  the cap, `coupling` proves (3) from sine inequalities, `finite` uses (4),
  `both` checks both coarse disjuncts, and `forward` and `reverse` check the generic
  clock bounds. `delayPair` checks both signed inequalities including the separate
  mark errors and adverse gap bounds. [CheckBlake.lean](CheckBlake.lean) binds independently written types.
  Lean does not prove the variational or trigonometric reasoning, physical hypotheses,
  trace extraction, Python implementation or membership of these recordings.
* [witness.py](witness.py) checks explicit homogeneous worlds by rational bounds.
  The two common examples meet the original 3D caps and all accepted horizontal
  constraints, including the disputed bearing. They do not fit the conflicting
  upper-band elevation. Removing only the long-gap B direction admits a counterexample
  on each date under the three original readings, with D actually zero, d=250 m,
  c=1550 m/s and a stationary listener 20 m closer to A. Each world has a **single**
  timing assignment per mark consistent with original and repicked samples. The
  signed arrivals are +13.825993 and −5.004584 ms to within .000001 ms. These are
  examples of ambiguity under a weaker model, not observed events. The two alternatives
  are separate by date. A negative value permits earlier hearing but cannot show that
  an animal heard the pulse.
* Alternative controls keeping every other accepted 3D reading produce −3.1941 ms
  with 24 ms assigned A delay on both instruments in case 9 and −0.49755 ms without
  it in case 18. Here a delayed mark is a timing nuisance parameter, without a
  physical reflector model. The zero-delay examples above need no such parameter.
* Uniform and two-layer synthetic geometries probe the signs, timing boundary and
  rotated inequality. A horizontally varying obstacle or speed profile can break
  (1). A direction from a later path can violate the angular premises even with
  the right measured time. Contacts, source identity and earlier cues are outside
  this calculation.
