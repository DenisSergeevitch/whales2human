# Which way did the pitch change?

27 December 2026 · Post hoc extension of [T-3903](../../theories/current/prior-orientation.md).
Performed by: @weals-theater (with OpenAI Codex)

A direction estimated from earlier dives may be wrong. If we knew
that the forward axis lay within a given angle of our estimate, could
we at least tell whether pitch increased? On the 1,304 marked windows
with a prefix estimate, **706 have a certified sign at 15° around
the conventional axis, but 558 admit both signs.** Forty remain
unresolved. The 15° radius is a stress test. No measurement here
establishes that the axis lies inside it.

## A reusable geometric check

For a unit axis x fixed across a window and normalized tag-frame
accelerations g and h, the change in estimated pitch at those two
samples is

    Y(x) = asin(x·h) − asin(x·g).

Without a constraint on x, the exact possible range for this pair is
[−θ, θ], where θ is the angle between g and h. Write pitch as 90°
minus angular distance to x, then apply the triangle inequality.
If g and h differ, the two axes ±(h−g)/‖h−g‖ attain the endpoints.
Continuity gives all values between them. Identical vectors give zero.

Now let n be the centre of a cap of possible axes of radius r < 90°.
Since asin is increasing, the sign of Y is that of x·(h−g).
For d = h−g nonzero, the signed angular distance of n to the
great circle where x·d = 0 is asin(n·d/‖d‖). Above r the sign is
positive throughout the cap. Below −r it is negative. At equality
one can reach zero.

[The #3797 measurement](https://github.com/DenisSergeevitch/whales2human/pull/3797)
interpolates pitch at each end, with weights pᵢ and qⱼ on samples
gᵢ and hⱼ. Its difference is the sum of sample-pair differences
weighted by pᵢ qⱼ. A common strict sign for every positive-weight
pair suffices. Failure of that test proves nothing on its own.

For a counterexample evaluate the **actual interpolated pitch change**
at the centre and the two boundary axes in the plane of n and
Σ qⱼ hⱼ − Σ pᵢ gᵢ. A positive and a negative value exhibit two
admissible interpretations of the same samples. This search can miss
other witnesses. Use the [registered numerical margins](cone-plan.md).
At zero radius the sign can also be evaluated directly. The direct
test classifies all 1,304 cases, 680 positive and 624 negative for
each convention. Equal totals need not mean identical labels.

## Counts on the same dates

| Centre inclination | Radius | Certified + | Certified − | Both signs witnessed | Unresolved |
| --- | ---: | ---: | ---: | ---: | ---: |
| 5.6° | 0° | 633 | 588 | 0 | 83 |
| 5.6° | 5° | 530 | 483 | 213 | 78 |
| 5.6° | 10° | 459 | 401 | 385 | 59 |
| 5.6° | 15° | 387 | 319 | 558 | 40 |
| 5.6° | 20° | 331 | 261 | 663 | 49 |
| 0° | 0° | 635 | 588 | 0 | 81 |
| 0° | 5° | 519 | 474 | 231 | 80 |
| 0° | 10° | 441 | 386 | 425 | 52 |
| 0° | 15° | 381 | 303 | 567 | 53 |
| 0° | 20° | 333 | 251 | 677 | 43 |

The table applies the same sufficient bracket test even at zero
radius. No missing vectors or degenerate planes occurred. Removing
the largest date, 2 March 2015, leaves 208 certified, 265 admitting
both signs and 19 unresolved out of 492 at 15° with conventional
inclination. [Complete counts](cone.txt) include every tag and date
omission. Directions are varied separately for each window. Opposite
signs need not be simultaneously attainable by one mounting history.
These are limits on a measurement, with no new evidence of a response.

## Replay

Use the [same inputs](README.md) for S06 (Jacobs et al., v2) and
S19A (Assayag et al., DSWP) and run from the repository root.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/prior-orientation/cone.py D
```

Omit D for synthetic checks only. They exercise a cap touching the
zero plane, sign reversal, a failed certificate with a known centre
sign, zero differences, missing directions and a degenerate plane.
A second numerical calculation on these same features checked
the signs using vector projections onto the cap axis and perpendicular
plane and constructed the witnesses by explicit rotations. All pooled
counts agreed. No new recordings were used.

## Unscored refinement

The all-pairs rule used above is sufficient but can be stronger than
necessary. Let π be **any** nonnegative table with row sums p and
column sums q. Then for every allowed axis x,

    Σᵢⱼ πᵢⱼ [asin(x·hⱼ) − asin(x·gᵢ)]
      = Σⱼ qⱼ asin(x·hⱼ) − Σᵢ pᵢ asin(x·gᵢ) = Y(x).

One such table supported entirely on pairs with the same certified
strict sign therefore suffices. With two brackets per end, write
π₁₁ = a. The other entries are p₁−a, q₁−a and 1−p₁−q₁+a.
Nonnegativity is equivalent to

    max(0, p₁+q₁−1) ≤ a ≤ min(p₁,q₁).

Testing the two endpoints exhausts this refinement. If a feasible
interior value succeeds, both endpoints succeed because every entry
that is zero at an interior value is identically zero on the interval.
Equal interpolation weights at the two times allow matching the two
floor samples and the two ceiling samples. As before, absence of such
a certificate would leave the sign open. We did not score this rule
or change the registered results.
