# Why the bounds meet

[T-3498](../../theories/current/isolated-dip.md) ·
[Original question](plan.md) · [Weaker second dip](weaker.md) ·
[Replay](README.md) · [Checked results](results.txt)

All statements below are about the specified measurement model.
There are no probabilities, fitted movement traces or assumptions
of independence between pairs.

## What information survives the controls?

Write H(c,w) for the 61 overlaps of a rectangle of **center 3+c**
and **width w** with the one-second windows centered at 1.5, 1.6,
…, 7.5 s after the first click. This shorthand uses offsets and
widths. The plan uses the two endpoints. An active call contributes
A times H(c,w) in deficit units. Here A ≥ 1, 1 ≤ w ≤ 3 and
|c−d| ≤ .15 with d the sum of that call's printed gaps.

Each trace can include any linear combination of a constant, time,
H(0,w) at widths 1, 1.2, …, 3, and H(p,2) for its own prediction
p = min(3, first gap × number of gaps). Let N be the sum of the two
spaces. The traces can also share an arbitrary vector.

Suppose two signal pairs have differences equal modulo N. The
difference of the two signals on arm one minus that on arm two
can be written as a nuisance on arm one minus a nuisance on arm two.
Subtract those nuisances. What remains on the two arms is identical
and can be absorbed into a shared vector. The two hypotheses can
therefore give **the same two complete observations**, with zero
error. We use only this sufficient test of ambiguity.

## A single number and any decoder

A linear measurement that responds to any nuisance can take every
real value even at the null. Canceling every shared vector makes
the rows on the traces opposites. Thus use a nonzero row w on
the first trace minus the second, orthogonal to N. Divide it by
its absolute sum. The decoder can undo any nonzero scaling.

Let g = .00010001. Each trace has entrywise error strictly below
g/4 in magnitude. On a difference the row error fills the **open**
interval (−g/2, g/2). For any interior value e, use errors of
±(e/2) times the coordinate signs of w on the two traces. Thus
every possible noiseless score at unit amplitude must have magnitude
at least g to avoid overlap with the null. Equality is enough.

The allowed centers and widths form a connected closed rectangle.
Each overlap is continuous, including where an endpoint touches a
window edge. A qualifying score cannot change sign on this rectangle.
An unbounded amplitude extends each nonzero score to a whole ray.
For identifying which trace alone is active the two rays must be
opposite. Accounting for the minus sign in the difference and
possibly negating w gives the necessary and sufficient inequalities

    w · v ≥ g    and    w · u ≥ g

for all allowed shapes v on the first arm and u on the second.
Decide first above g/2, second below −g/2 and neither in between.
At either exact threshold return neither. No allowed observation
needs that tie rule.

**Binary detection when both may be active.** Suppose instead that
we only ask whether there is any dip and allow independent amplitudes
at least one on each active arm. The two individual rays must now
point in the same direction. Opposite rays would allow two amplitudes
large enough to cancel exactly. Hence, up to orientation, we need

    w · v ≥ g    and    w · u ≤ −g.

This suffices by addition. These are precisely the positive scores
on the two separate traces used in
[#3381](https://github.com/DenisSergeevitch/whales2human/pull/3381).
The pinned [zero-margin identities](https://github.com/weals-theater/whales2human/blob/3cb6ca137854eaa44dd294e0bfc4db685280eea9/experiments/width-guard/identity.py)
exclude 14,592 pairs. Their use of intermediate onset widths is
valid because H(0,w) interpolates linearly between successive
protected widths. The remaining pair, 444/644, passes the
[integer witness](https://github.com/weals-theater/whales2human/blob/3cb6ca137854eaa44dd294e0bfc4db685280eea9/experiments/width-guard/witness.py)
and spacing. The witness kills both paces by the same interpolation
principle for center offsets.
This conclusion concerns a single scalar. For contrast, lines
106/624 in the isolated packing admit one common pulse. Either
location alone can be identified, but equal simultaneous pulses
are themselves a shared background.

## From a continuum of shapes to a finite proof

For endpoints a and b each coordinate is the length of the
intersection with a fixed interval. It is affine where neither
endpoint crosses a window endpoint. Cut the allowed parallelogram
in (a,b) by all vertical and horizontal lines at those endpoints.
On each closed piece a linear score takes both extrema at vertices.
The same holds for a restricted width interval. [model.py](model.py)
intersects every pair of nonparallel boundary lines, tests the
result against the original inequalities and verifies each exact
intersection in units of 10⁻¹⁶ s. This includes vertices shared by
several pieces.

For an integer row z write L for its absolute sum and S = 10¹⁶.
Check L > 0, all 15 dot products with the controls zero, and
10⁸ times each dot product with a pulse in ticks at least 10001 SL.
The normalized row is z/L. Rounding of displayed minima affects
no comparison.

## Which pairs can be ruled out?

Consider every same-tag, same-click-count pair with start distance
strictly greater than 18 s. Apply the following exclusions in order.

1. **Protected pulse.** If either center range contains 0 or either
   pace prediction, an allowed width-two target is in N. It can be
   mistaken for the null.
2. **Interpolation.** H(c,2) is affine over each closed tenth of a
   second between grid points. Two distinct pace offsets in such a
   cell span every width-two profile in the cell, even outside the
   interval between them. If either center range reaches the cell,
   the same null ambiguity follows.
3. **Split pulse.** If one arm permits H(p−.5,1) and the other
   H(p+.5,1), their sum is H(p,2). Either order works. The two
   single-arm hypotheses give differences v and −u, equal modulo N.
4. **Endpoint exchange, single row only.** Take two protected
   width-two rectangles with offsets p and q drawn from zero and
   the two paces. Swap right endpoints. With |p−q| ≤ 1, the new
   widths 2±(p−q) are allowed. If one arm permits center offset
   (p+q)/2, both resulting rectangles are targets for that arm.
   Their sum equals the sum of the original protected profiles.
   A row killing N cannot give a strictly positive score to both.
   This mixture need not be an allowed single pulse.

The first three exclusions leave an upper graph for complete
observations. The fourth further reduces the scalar graph.
We do not assume all remaining pairs work.

## Why two scores can beat one

For each of four additional examples take two rows on the difference.
The first passes on first-arm widths [1,2] and the second on [2,3].
Both pass on **every** second-arm pulse. Use the larger of the two
normalized scores with the same two thresholds. On a first-arm pulse
at least one score exceeds g/2. On a second-arm pulse both fall below
−g/2. At the null both stay between the thresholds. No width is
given to the decoder. Each of the four pairs fails the single-row
endpoint exchange test. Fitting more pairs requires rearranging some
other edges too.

## Why no larger packing fits

Each closed 18-second interval on one tag can contain at most one
selected endpoint. Place integer credits on such intervals, each
starting at a listed call. A call inherits all credits on intervals
containing its start on that tag. [packing.py](packing.py) checks
that the two endpoints of **every** edge of the relevant upper
graph receive at least two credits in total. Each credit can be
used only once across the chosen pairs. The sum of the credits on
one tag, divided by two and rounded down, therefore bounds that tag.
Intervals cover all click counts together.

The explicit packings obey every within-tag distance across all
calls. Their counts equal these bounds **on each tag**. Tags each
belong to one date, dates to one linked group. The upper bounds
thus certify the date and group limits as well. Deleting whole dates
keeps exactly the counts on the remaining dates since no pair
crosses dates and the group map stays fixed.

## Supplement with a weaker second dip

For first-arm dominance the clean difference is A(v−r u) with
0 ≤ r ≤ .1. For second-arm dominance it is A(r v−u). In either
case A ≥ 1. The earlier necessity of sign and magnitude still
holds by connectedness, including r = 0. For a normalized row w
the first-arm condition is exactly

    10 min(w · v) − max(0, max(w · u)) ≥ 10 g.

Swap v and u for second-arm dominance. The endpoint values of r
suffice by affinity. The minima can be restricted to slices of
the dominant family when combining several rows. The subtracted
maxima always use the **entire** opposite family.

**Five excluded original scalar pairs.** For one such pair give
positive terms on each family total weights α₁ and α₂. Give
subtracted terms total weights β₁ and β₂. All term weights are
nonnegative, α₁+α₂ > 0, 10β₁ ≤ α₂ and 10β₂ ≤ α₁. By the displayed
inequality and its converse in arm order the combined score must
be at least g(α₁+α₂). Adding any nuisance cannot change it. Each
certificate adds a nuisance and leaves every coordinate strictly
smaller in absolute value than g(α₁+α₂), contradicting the unit
absolute budget. This is an exclusion for a scalar only.

**Extra row for the lower bound.** The planned two rows work on
3038/3077. For 3048/3091 the search for that construction did not
succeed. We then subdivided the second arm too. For first dominance
with width at most 2 use x. For first dominance with width at least
2 require both y and z. For second dominance require x for all
widths, y up to 2.5 and z from 2.5. Each of x, y, z denotes a
normalized row score. Use

    max(x, min(y, z)).

First dominance makes either x or both of y and z exceed g/2.
Second dominance makes x and at least one of y and z fall below
−g/2. This exploratory extension supplies the last pair. It says
nothing about the minimum number of rows for that pair.

**A tighter upper bound for complete observations.** The isolated
bound of 69 still applies. The following extra identity emerged
during the search. All five remaining candidate partners of line
1198 admit an ambiguity. Take 1198 first. Put x = d₁+.15, p = p₁
and f = max(1,d₂−.15). In seconds, the verifier checks

    .4 ≤ x < p < .5,        1 ≤ f < 1.1,
    A = (.5−p)(1.1−f),      B = (p−x) .1,      C = (p−x)(f−1).

Multiply A, B, C by a common factor of 10³² for the integer check.
Then A and B are at least one, 0 ≤ C ≤ A/10 and all nonzero terms
below have admissible centers and widths. Compare first dominance
with a weaker second pulse against second dominance alone. The
difference of their two clean differences is

    A H(x,2) − C H(1.1,1) + B H(f,1)
      = (A+B−C) H(p,2) − (B−C) H(0,1).

Indeed, interpolate H(f,1) on [1,1.1] to turn the middle terms
into (B−C) H(1,1). Split H(.5,2) into H(0,1) and H(1,1), then
interpolate H(p,2) between x and .5. The right side belongs to N.
[stress.py](stress.py) checks the equality coordinate by coordinate.
Removing these five edges and counting intervals gives 29 pairs
on 2 March 2015 and 68 overall. The explicit construction reaches
both limits. No search failure is used as an impossibility proof.

## Consequences for intermediate amplitude limits

These are bounds read from the same certificates after both tests.
Let r be the largest permitted weak-to-dominant amplitude ratio.
Enlarging r only adds hypotheses, so the maximum pair count cannot
increase. The one-row count is thus 67 throughout [0,.1].

For each slice of each original complete-profile row, take m to be
the minimum normalized dominant score and h the largest nonnegative
opposite score, using zero if the opposite maximum is negative.
The inequality m−r h ≥ g holds up to (m−g)/h when h > 0 and for
every r when h = 0. The smallest of these limits is about .00489324.
The original construction therefore achieves 69 for r up through
that exact minimum. No optimality of the chosen rows is assumed.

For partner 1112, C/A is about .01026332. For three other partners
C = 0, so those ambiguities are possible even in the isolated model.
Those three edges were harmless extras in the original upper graph.
The largest C/A, on partner 843, is about .04252771. All
five exclusions apply together at this exact ratio and above.
The 68-pair construction still works up through .1. Hence the
maximum is 68 on that interval. Between the two rational bounds
in [results.txt](results.txt), the maximum is 68 or 69. No claim
about a sharp transition point.
