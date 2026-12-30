# A timing bound with one component missing

T-4935 · [Measurements](README.md) · [Code](boxes.py) ·
[Independent calculation](cone_check.py)

## From the tilted plane to horizontal bearings

Let u = 1450 m/s, w = 1550 m/s, m = u/w. From a station back
along a shortest ray take the unit direction n and q = (u/c) n.
Its norm lies in [m,1]. The plane-wave time offset at displacement
r from the corner hydrophone is −r·q/u. A source on positive
device x reaches 2 before 3. Hydrophone 4 is on positive y. In
samples, with a, b the two device lengths in metres,

    t23 = −16000 a qx/u,    t34 = 16000 b qy/u,    t24 = t23+t34.

Normalizing the two observed components together would implicitly
impose an elevation and a speed.

Each reading gives a union of lag intervals. Intersect across the
three readings for each pair. Tile t23 and t34 in sixteenths of a
sample. Closed endpoints, including a single feasible lag, count.
Drop a box only if its possible sum misses the t24 intervals
or the minimum qx²+qy² exceeds 1. For minimum squared sum l
allow every qz between ±sqrt(1−l). Forgetting the lower norm
bound m enlarges the set. The reflection through the tilted
sensor plane is retained.

Let v be up in device coordinates from lean and tilt azimuth.
Let e be the normalized horizontal projection of device x, f = v × e.
In this basis the fitted angle points from 384 to 705. The rows of
the device-to-world matrix are e rotated towards f by that angle,
the horizontal perpendicular and v. In case 9 the tilt is 18.2°
on 384 and 1.7° on 705. Consequently the unobserved component in
the device can change both horizontal coordinates in the world.

### Enclosures

* The integer grid step maps to 725/(128·length in mm) in a
  component of q. Use integers for the sum and norm screens.
  Round components outward at 10⁻⁸. For the root use integer
  floor then add one outward unit.
* Project the eight corners of every box. The complement of the
  largest circular gap proposes an arc. Round its centre to the
  nearest millidegree. Round the half-width plus centre shift up
  and add 0.002°. Discard the direction if the half-width reaches
  90° or the centre projection can be nonpositive.
* Certify the two half-spaces of a narrow arc on every box by
  minimizing the dot products with the inward normals. For
  v=(x,y,z) use d=sqrt(1−x²), e=(d,−xy/d,−xz/d),
  f=(0,z/d,−y/d). Use the rational sine enclosures from
  [T-4535](../two-clocks/verify.py), outward square roots as
  above and interval products. Round each normal component
  outward in the device frame at 10⁻⁸. Each dot product fits in
  a signed 64-bit integer after scaling by 10¹⁶. A failed
  containment check stops the run. This method also lower-bounds
  the least projection Q on the arc centre, hence the least
  horizontal norm. Floating calculations propose the arc. Linear
  inequalities certify it.
* Within-station differences cancel common yaw. Subtract both arc
  radii from the distance between centres, clipping at zero, to
  get a lower angle φ. For B's unsigned angles α and β to the
  inward baseline allow ±10° extra at each station. Let R be
  horizontal range from the first station to B. Then
  R sin(α+β) = baseline · sin β. Truncate each upper angle at
  180° minus the other's minimum. Use the smaller endpoint sine
  in the numerator and the maximum sine over possible sums in
  the denominator. These extrema can be incompatible, weakening
  the lower bound. A missing B bearing or a zero denominator
  contributes zero. An impossible triangle triggers abstention.
  Collinear limits with vanishing numerator give no positive range.

## Propagation and a possible listener

Assume an unobstructed slab with static isotropic speed varying
only in depth. Measure fastest time T in metres by multiplying
seconds by u. For station X write a=T(A,X), b=T(B,X), U=T(A,B).
Let x,R be the horizontal ranges of A and B from X.

Rotate B about X to B′ on A's azimuth at unchanged horizontal
range and depth. Then T(B′,X)=b. By the triangle inequality
T(A,B′)≥|a−b|. For horizontal separation L>0 of A and B, compress
the horizontal part of any A–B path by λ=|x−R|/L. Rotate to end
at B′ and keep all vertical motion. Form a vector from the
compressed scaled length element and sqrt(1−λ²) times the original
scaled horizontal length element. Its norm is the original scaled
length element. The norm of the vector integral cannot exceed
the integral of the norm. Its components are at least |a−b|
and m sqrt(1−λ²) L. Since L²−(x−R)² ≥ 2(1−cos φ)xR, taking the
infimum gives

    U² ≥ (a−b)² + 2 m² (1−cos φ) x R.

With a zero horizontal range take φ=0. For L=0 use the triangle
inequality. This is the [rotated endpoint inequality of T-4890](https://github.com/weals-theater/whales2human/blob/ad2626e19ab372f4eb8dee39b3fdea319666c71b/experiments/turning-ray/proof.md),
following [T-4535](../two-clocks/proof.md) and the energy
comparison of [T-4581](../layered-clock/proof.md).

Here we use the **horizontal norm directly from the plane delays**.
Along a shortest ray from A with conserved horizontal slowness
and constant horizontal heading, the horizontal fraction of
the tangent at depth z is at least Q c(z)/u. Integrating in
Euclidean arclength gives x ≥ Q a because c/u ≥ 1 ≥ u/c.
Use U+a−b ≤ 2a, U+b−a ≥ 0 and factor the difference of squares.

    U+b−a ≥ m² (1−cos φ) Q R.

For a=0 use the zero-angle convention. This step needs the
selected directions to bound shortest paths. A delayed copy at
another bearing can invalidate the assumption.

Let g be the B−A measured gap at X in ms. Allow ±2 ms per mark
and up to D extra ms on the A path. The B−A emission gap is at most
g+4+D+1000(a−b)/u. If A reaches B's listening point at t ms
relative to B's emission, the listening point can be within
20+20|t|/1000 metres of B. Appending a segment to B costs at
most this many scaled metres. For t ≤ h and h ≥ 0 we have
1450 t+20|t| ≤ 1470 h, even for arrival before B emitted. Thus

    1470 h ≥ 1000 m² (1−cos φ) Q R − 1450 (g+4+D) − 20000.

Take the largest signed gap for each station and direction.
Use the larger station result and the smaller of the two role
assignments. A nonpositive value gives no positive floor. Round
φ/2 down to a millidegree before evaluating 2 sin²(φ/2). Floors
are conditional on the delay intervals, timing limits, instrument
calibration, physical association and propagation model. No
confidence level is attached to these assumptions.
