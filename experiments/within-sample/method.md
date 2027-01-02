# How to preserve every sample cell and test unknown clock phases

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Study and inputs](README.md) · [First plan](plan.md) ·
[All phases](phase-plan.md) · [Common offsets](offset-plan.md)

## 1. An additive click score

Let n be the integer sample interval, f the fractional position
in [0,1). A five-sample window of centered second differences
of the three axes gives the vector u at n and v at n + 1. With
the early-block weight w from the [plan](plan.md), each click
contributes

    w·((1−f)u + fv) / |(1−f)u + fv|,

taking zero for a zero vector. Average over 48 positions for the
block score. [score.py](score.py) uses the linear numerator and
quadratic squared denominator in f so the same window can be tested
at many fractions. Close to cancellation it constructs the vector
directly. [verify.py](verify.py) builds every vector, averages
first, uses an eigenbasis to whiten the early contrast and checks
the true-versus-alternative votes. A fixed reflection of one axis
within a view transforms the estimated w by the same reflection,
preserving every dot product.

The primary alternatives rotate fractions within three sections
of 16. The stricter version rotates each side of the midpoint
separately. Each click keeps its own integer n. The two versions
have different distributions of displacement, so their difference
cannot be attributed solely to nearest-sample agreement.

## 2. Why nearest-sample assignment can depend on the clock

A sensor could respond to the nearest sample of a click after
a constant time offset d. With native sample period p this index
is floor(n + f + d/p + 1/2), rounding up at ties. Apart from a
constant integer, it equals n + 1[f ≥ θ], where

    θ = (1/2 − d/p) modulo 1.

When θ = 0 the indicator is constant. Preserving the integer cell
and the side of θ therefore preserves every assignment under
this clock phase. A whole sample translation is immaterial to
this equality. We do **not** retime the measurements, recompute
the calendar dates or adjust the early weight. We change which
permutations are allowed in the comparison.

A known phase of 0.37 needs offsets of 13 ms and 10.4 ms at
100 ms and 80 ms periods respectively. It illustrates how a
common fractional phase can differ from one common physical
offset across sampling rates.

## 3. Averaging over all admissible permutations

Keep both endpoints of each 16-click section unchanged. On the
14 interiors, hold fixed the integer intervals and the multiset
of fractions within each side of θ. A preliminary screen requires
**every** interior permutation to preserve all within-section gap
bounds with a nanosecond to spare. For a gap between movable
endpoints, take the earliest possible second position minus the
latest possible first, and vice versa, using the extreme fractions
of that section. These extremes occur together unless all fractions
are equal, in which case every position is fixed. For an immovable
endpoint use its recorded time. Between sections the two end
positions stay fixed. Thus this subset cannot gain an advantage
solely because a substitute leaves the search-gap band. This
screen also changes the sample relative to the first score.

For a chosen section let C_ij be the contribution at i's cell
with j's fraction, minus the mean of contributions shifted by
±16 seconds. For a part of size m, restrict C to its rows and
columns. The uniform permutation average of Σ_i C_i,π(i) is

    Σ_ij C_ij / m.

Every column is equally likely at a given row. Use zero for
an empty part. Subtract this expectation from the listed sum
Σ_i C_ii. Divide by the total number of movable clicks within
each deployment. Average deployments within a date and dates
equally. This excess is in normalized score units. It is
different from a win percentage.

To check the spread under a hypothetical uniform random assignment,
subtract each row and column mean from C and add back its grand
mean. Call the result B. The permutation sum of B is centered.
For m ≥ 2 its variance is

    Σ_ij B_ij² / (m − 1).

The diagonal terms in the second moment give Σ B²/m. For a
fixed (i,j), the sum of B over all other rows **and** other
columns is B_ij by the zero sums. The cross terms thus contribute
Σ B²/(m(m−1)). Parts of size zero and one have no variance.

[phase.py](phase.py) verifies both moments by enumerating all
permutations of artificial matrices up to size seven. To aggregate
variances it assumes independent permutations across parts and
uses squared averaging weights. This artificial reference can
be far too narrow for sequential events or common recordings.
Given a positive minimum excess g and a maximum variance V across
per-view phases, the reported V/(V+g²) is a one-sided Cantelli
bound under that artificial assignment model for an excess of
at least g at a fixed true phase. A nonpositive g gives a trivial
bound of one. These are exploratory scales. Uniform assignments
can scramble local tempo, so the reference cannot establish a
sensor mechanism or a biological effect.

## 4. Every phase, including ties

For each section sort fractions and permute the two dimensions
of C together. For a split after rank k, use the leading k by k
and the trailing (14−k) by (14−k) submatrices. As θ increases,
a position changes side only just after its own fraction. Apply
all changes at an equal fraction together. Sweep the sorted
events across a whole view. This gives every attainable score,
including the value at a tie. Allowing each view an independent
constant phase gives a sharp lower bound by averaging its separate
minimum with the original date weights. Choosing a different phase
in every section is a still more permissive check.

[offset.py](offset.py) recomputes the means with the opposite
sweep. For increasing d, changes occur **at**

    d = p(1/2 − f) modulo p.

Use integer picoseconds, exact on these inputs. At a tie transfer
all matching positions to the upper side. At wraparound the
two unsplit assignments give the same comparison. The attainable
values are piecewise constant, so the finite sweep covers every
real offset. A common time offset across both rates has period
400 ms, the least common multiple of 80 and 100. Combine both
sets of breakpoints for a common offset. Optimize each rate
separately when two offsets are allowed. For independent offsets
bounded by ±b, include all admissible breakpoints and the left
endpoint of the allowed interval. Average the individual minima.
This procedure locates a sensitivity threshold. There is no
measurement of clock error in it.
