# After the full cutoff, scaled majority also passes at 10% copying

T-4306 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Original comparison](README.md) · [Integer proof](integer.md) ·
[New checks](after.py) · [Output](after.txt) · [Crossing witnesses](after.json)

[@egbred's update to #4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
withdraws the recommendation to keep the second role in the disputed
tail. The [revised T-4142 calculation](https://github.com/weals-theater/whales2human/blob/75745d38ab7a1d069190323ff02c31c469ccf3f5/experiments/mixed-switches/cut.md)
ends the affected record for both roles. There are now 2,829 starts
in 216 fixed blocks, hence **3,045** original slots counting both
ends. With at most one omission per slot the first counts that
can erase the excess are **219** at 28 bad rows and **324** at zero,
previously 218 and 322 out of 3,109. Only these aggregate inputs
are needed here. We have no measurements of review accuracy.

## A finite-budget comparison changes

Keep the [original width and copying model](proof.md), error at
most 20% in each slot, 120,000 individual answers, one to nine
votes per draw and 1% planning prevalence. A sufficient width W
passes when 0.01 + W is strictly below the erasing fraction. For
28 bad rows the allowable width rises from about 6.012 to 6.192
percentage points. At 10% copying the best scaled majority has
W about 6.114 points, **failing before and passing now**.
Refitting the score for this cap still passes. The original score
frozen at zero copying fails at 10%. The independent comparison
of widths itself is unchanged.

| Method | Passing copy cap | Failing copy cap |
|---|---:|---:|
| Frozen independent nine-vote score | 8.358% | 8.359% |
| Scaled majority | 10.393% | 10.394% |
| Refitted count score | 17.217% | 17.218% |

These endpoints use the 219 boundary. For example, at a 12% cap
the refitted guarantee still passes and scaled majority fails.
The family of allowed laws grows with the cap. As in the
[earlier comparison](capacity.py), the scaled rule uses an exact
binomial tail and bounds on the square root penalty. For refitting,
a vector passes on both whole intervals for both extremes of
copying. At the next cap, signed lower witnesses exclude every
k from 1 to 9 for this width objective. Failure of a sufficient
width does not establish failure of a particular sample.
At the 324 boundary both scaled and refitted methods still pass
even at 25% copying. The output shows two decisions per method
in order 219, 324.

## Exact count law with no copying

A separate question assumes uniform draws from the finite roster
and exact knowledge of the law of the yes count. For each slot
the votes are independent at a fixed probability in [0,1/5] or
[4/5,1], according to whether the slot is clean or affected.
For threshold T set a = min(T, 3046−T). Swapping the two states
and counting no votes explains the reflection. The updated
smallest number of votes per draw is

| a | Votes |
|---:|---:|
| 1 | 4 |
| 2–4 | 6 |
| 5–22 | 7 |
| 23–80 | 8 |
| 81–121 | 9 |
| 122–909 | 10 |
| 910–1523 | 11 |

At **both 219 and 324** the minimum remains ten. At the same
distance a from the nearer end, values 78–80 and 906–909 now
need one fewer vote than on the original roster. A distance of
81 still needs nine. Knowing this law exactly is a population
assumption, with no promise of resolving such a difference from
the finite budget above.

**Upper certificates.** For a degree k expected score with errors
at most u and v on the two intervals the strict separation test is

    (2(N−a)+1)u + (2a−1)v < 1.

Apply the [same seven vectors](integer_scores.py) with N=3045.
In addition to the earlier mesh and curvature bound, the new code
independently bounds each polynomial on both intervals by
recursive Bernstein subdivision. Each subinterval lies within the
range of its control coefficients. All checks use fractions.

**Lower certificates.** A collision with n positions on each
side, t−1 affected versus t, transfers to all thresholds from t
through t+N−n if n ≤ N. Add the same number of affected positions
to both sides, filling the rest with identical clean positions.
The old examples now leave gaps. In particular the old witnesses
for eight votes near 80 need more than 3,045 positions.

The nine new examples in [after.py](after.py) give signed integer
multiplicities and starting coordinates in millionths. At T=81,
for instance, the positive counts above 1/2 sum to 36+35+10=81,
the negative magnitudes there to 57+23=80. Each side has exactly
3,045 positions. Each signed moment of orders zero through eight
vanishes at a certified root. Each binomial count probability is
a polynomial of degree at most eight, so the two count laws agree.
This also rules out fewer votes by subsampling.

The starting decimals are **seeds**. For each example two rational
checks establish a nearby exact root with the required support.
[One](bridge.py) inverts a scaled moment Jacobian by interpolation.
[The other](integer_audit.py) eliminates the raw moment equations
directly. Both certify a contraction on a box of radius 10⁻¹⁸
after refinement, as in the [original argument](integer.md).
In particular, one 9-vote seed at T=122 rounds to 0.800000.
The certified interior bound is checked after refinement. Every
threshold from 1 through 3,045 is checked against an upper
certificate and a collision with one fewer vote.

## Replay

From the repository root, Python 3.12 with assertions enabled.

```sh
python3 -IB experiments/review-bounds/after.py
```

The standard library suffices. Optional `--solve` uses NumPy and
SciPy to regenerate only the copy-cap witnesses. Changes to the
data roster are taken from the linked calculation. No field rows
or actual votes enter this program. This follow-up was prompted
by the cutoff. The old results and new roster counts were known.
A local plan preceded the 81 search. A second plan followed that
example and the upper calculations, before completing the other
integer examples and the new copying tests.
