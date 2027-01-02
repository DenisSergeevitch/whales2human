# What the two sensors fix

[T-3799](../../theories/current/magnetic-twist.md) · [Plan](plan.md)
· [Worked example](example.py)

A net turn is the smaller rotation between two instantaneous
orientations. It can be zero after turning out and back.
Consider a rigid tag in a fixed, uniform magnetic direction.
Use coordinate axes in which the field direction is the third
unit vector, and the vertical that contributes one g has
coordinates u = (r,0,h), with r = √(1−h²) > 0.

## One free angle per instant

Let m be the observed field direction in the tag frame. Let n
be the direction of the part of measured acceleration A orthogonal
to m. Require that part to be nonzero. The matrix

`B = [n, m × n, m]`

has orthonormal columns and determinant one. Every orientation
sending the field direction to m has form B Z(φ), where Z is
rotation around the third axis. Indeed, relative to B the mapping
must fix that axis. Write the accelerometer model in tag coordinates

`A = v(φ) + f(φ),    v(φ) = B Z(φ) u`.

Here f is an unspecified residual specific force. Rotating the
candidate vertical v simply transfers that change to f with
opposite sign. A and the full magnetic reading stay fixed. Allow
the measured magnetic magnitude as a sample-specific scale.

At φ = 0 the vertical has the largest dot product with A among
these orientations. Equivalently the residual has minimum length.
Writing a = A·m and b = A·n,

`A·v(φ) = a h + b r cos φ`.

Therefore **opposite signs give identical residual lengths and
identical vertical residuals**. The squared length is
|A|² + 1 − 2 A·v, the vertical component is A·v − 1.
The distance from the reference residual is exactly
2r |sin(φ/2)|. Bounding that distance by ε permits every
|φ| ≤ α, where α = 2 asin(min(1, ε/(2r))) on the principal branch.
This bounds a change in residual force. It does not bound the
total residual, which can already be large.

## Exact bounds on a turn

At the two endpoints write R = B₁ᵀ B₂. By cycling factors in
the trace, the relative orientation has trace

`tr(R Z(δ)) = R₃₃ + (R₁₁+R₂₂) cos δ + (R₁₂−R₂₁) sin δ`

with δ = φ₂−φ₁. The interval [−2α,2α] is attainable in full
by taking φ₁ = −δ/2, φ₂ = δ/2. The net angle θ has cosine
(trace−1)/2, since a rotation fixes its own axis and rotates
the perpendicular plane. Thus the maximum trace gives the
smallest turn. Check endpoints and stationary points. Equivalently
take the closest admissible δ to the phase of the sinusoid, then
the closest to its opposite for the largest angle. The amplitude
equals 1 + R₃₃. Since R₃₃ = m₁·m₂, the field alone bounds θ
below by the angle between field readings. A half turn remains
possible without an acceleration restriction.

For a **second calculation**, represent R by a unit quaternion
(x,y,z,w) with scalar w. The scalar of R Z(δ) is
w cos(δ/2) − z sin(δ/2). The absolute value for the reference
turn is hypot(w,z) cos(τ/2), with τ = 2 atan2(|z|,|w|).
For minimum and maximum θ replace τ by max(0,τ−2α) and
min(π,τ+2α) respectively. A zero amplitude fixes θ at π.

The smallest possible cue turn and largest control turn favor
a smaller turn at the cue. Reversing those choices favors a
larger turn at the cue. Their rankings bound every ranking.
These bounds are **jointly attainable** in the two-vector
model because no selected blocks on a tag share samples and
no relation between tags is imposed. Nonnegative averages
preserve the bounds. The interval describes extrema. Some
intermediate scores may be unavailable in a finite sample.

## A stronger test with the same force summaries

The extreme assignments need not agree on force length. For
a pair allowing both orders, move from the reference toward
the extreme favoring the opposite order. At a crossing, try
a small step farther and compare with *negating* those same
four angles. Count a witness only when these two assignments
give opposite strict orders. The [search rule](plan.md) is
constructive. A failed search would leave the question open.
Because the two assignments have opposite φ at each endpoint,
both force summaries agree. The same holds between samples
if the perturbations use opposite smooth profiles. Pre-call
inputs stay fixed. This is an ambiguity of the measurement model.
There is no enforcement of equations for a swimming body,
integrated depth, a fixed tag attachment or measured velocity.

## Check by hand

Take h = −0.6, r = 0.8. The observed magnetic direction is always
the third axis. Set measured A to the reference vertical at azimuths
0°, 4° in the call block, 0°, 5° in its control. Add twists
−0.5°, +0.5°, +0.5°, −0.5°. The turns become **5° and 4°**.
Negate the twists and they become **3° and 6°**. Every endpoint
in both worlds has residual length 1.6 sin(0.25°) = 0.00698129 g
and the same vertical component −0.00002437 g. The two readings
of each sensor at corresponding endpoints agree exactly.
