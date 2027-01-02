# A worst-pulse error for a shared stereo path

[Plan](plan.md) · [Calculation](score.py) · [Checks](verify.py)

## What is allowed to change?

The observation is a pair of finite, windowed two-channel spectra. Normalize each click by its own total Euclidean norm across channels and retained bins. For each frequency f we now have two complex column vectors u and v of length two. An unchanged stereo transfer at this bin would give two arbitrary scalar multiples of one common vector. No equality of source level, waveform, phase or spectral balance is required. The line can vary freely across frequencies. A coefficient may vanish. These are constraints on the analyzed vectors, with no claim that an actual physical filter acts diagonally on a short window.

For a proposed common line at every bin, project each column onto that line. Orthogonal projection gives its smallest possible perturbation into the line. Let E and F denote the sums of squared residuals for the first and second clicks. The desired relative correction radius is

    r = sqrt( minimum over lines of max(E,F) ).

Equivalently, r is the smallest radius of **two separate** error balls, one for each normalized click, admitting an unchanged transfer. The corrected vectors need not keep unit norm. Minimizing the sum of errors alone would allow one pulse to pay disproportionately.

## Why one scalar is enough

The residual projector B at one bin is any rank-one orthogonal projector on the complex plane of two channels. Write it as

    B = 1/2 [ 1+z    x−iy ]
            [ x+iy   1−z  ],    x²+y²+z² = 1.

The two real numbers u*Bu and v*Bv are affine functions of (x,y,z). The image of this sphere equals that of the filled ball. Indeed the linear part maps three real coordinates to two and has a nonzero kernel. Move any point of the ball along the kernel until it reaches the sphere. Thus the attainable residual pairs form a compact convex set. This uses complex channels and two residuals. The conclusion need not hold for a real-valued pair or for an arbitrary number of pulses.

Adding these sets over independent bins preserves compactness and convexity. At the smallest r² the summed set touches the square E ≤ r², F ≤ r², and is disjoint from E < r², F < r². A separating line has nonnegative coefficients because this latter region extends indefinitely down and left. Normalize the coefficients to p and 1−p. The contact point minimizes pE + (1−p)F at r². Conversely every such weighted minimum is at most r². For a fixed p the bins separate and each minimum is the smaller eigenvalue of the weighted outer-product matrix. Consequently

    r² = max over 0 ≤ p ≤ 1 of sum over bins λ_min(p uu* + (1−p) vv*).

The same p applies to every bin. The maximum over p must be taken **after** summation. The result is a common transfer criterion only. A single microphone, or two identical copies of it, has radius zero for every pair regardless of source spectra. Non-overlapping spectral supports also give zero and convey no discrimination.

## Evaluation

At one bin let a = u*u, b = v*v, c = |u*v|², h = |u₁v₂ − u₂v₁|² and q = 1−p. Twice the smaller eigenvalue is p a + q b minus

    G = sqrt( (p a − q b)² + 4 p q c ).

To avoid near cancellation, evaluate the eigenvalue as 2pqh / (p a + q b + G), with zero for a zero denominator. The sum is concave as an infimum of affine functions. Its slope at distinct eigenvalues is the sum of

    (a − b − ((p a − q b)(a + b) + 2(1−2p)c)/G) / 2.

At equality G = 0 choose zero for the ratio, a valid supergradient choice. [score.py](score.py) bisects the slope 52 times. In exact arithmetic the bracket width is 2⁻⁵². The objective has Lipschitz constant at most one since each weighted objective before minimization has slope E−F between −1 and 1. The corresponding radius error from interval width alone is at most 2⁻²⁶. Floating point is separate. [verify.py](verify.py) uses a generic complex eigensolver and bounded scalar minimization and checks to 10⁻⁷. The 10⁻⁶ decision margin is wider. This is a numerical check, not a proof of directed rounding.

For a proposed assignment take the larger of its two radii since each path can have its own line. The four marked clicks have disjoint roles in this assignment. Either assignment may fit, including both or neither.

## Bounded changes of gain and delay

Apply opposite log corrections to the two pulses as specified in the [plan](plan.md#can-an-instrument-or-movement-create-the-same-pattern). Renormalize each entire click after the correction. A unit vector changes with interchannel lag at speed at most π f_max/2 per second since the infinitesimal rotations of the two channels have opposite angular velocities bounded by this number. For gain in dB, the unnormalized derivative multiplies the channels by ±ln(10)/80. Differentiating normalization subtracts the real radial component, so the normalized speed is at most ln(10)/80 per dB.

Distance to the set of shared lines is 1-Lipschitz in the maximum of the two click norms by the triangle inequality. The assignments also use a maximum. Consequently the distance at any point in a cell differs from its value at a node or midpoint by at most

    (π f_max/2) |change in seconds| + (ln(10)/80) |change in dB|.

At 35 kHz and half of a 0.125 µs by 0.125 dB grid step this is 0.005235012 rounded. The program uses the unrounded value. Each of the two paths can choose its own correction. The minimum over corrections of the larger path cost is therefore the larger of the two separately minimized costs. This enlargement can rescue an assignment, or let both through, and cannot rule out an already admitted assignment.

[drift.py](drift.py) brackets the corrected minimum with a grid witness and a bound below every point, and analogously brackets the maximum. Compatibility with *some* correction is weaker than compatibility with *every* correction. In a [prespecified follow-up](extra-plan.md) after the first grid, [extra.py](extra.py) subdivides only undecided cells for the minimum. The bound about their centers halves each time. A passing center is enough to admit the candidate. A row is excluded only when all cells are excluded on at least one path. For each refined edge the lowest center at each level is rechecked with the independent solver. There is a 10⁻⁷ allowance in addition to the decision margin.

## One moving path can force a pairing

Consider four equal-amplitude observations a quarter second apart with all power in the 20 kHz bin. The same instrument has interchannel delays of +4, −4, +4, −4 µs, obtainable with a single sinusoidal lag of period half a second. Each normalized channel pair is proportional to (exp(−iπ f τ), exp(iπ f τ)). The chronological assignment has zero cost. Swapping the second clicks has radius sin(0.08π) ≈ 0.24869. Every intermediate positive tolerance below that value identifies a unique pairing in this constructed one-path example. [extra.py](extra.py) checks this value. This is a transfer model, not an assertion that the measured tag moved this way. Relative motion, an independently measured filter or additional spatial channels are needed to bound that rival.
