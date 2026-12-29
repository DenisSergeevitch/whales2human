# Which two marks should stay attached to a gap audit?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Question and comparison

Do true roles change more often than expected from their own long-run
proportions? [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
allows a check of adjacency linked to the preceding mark when registration
depends on the current state. Here even a detector that misses more
repeats than switches is allowed. We predict that **both endpoint marks**
and one verified bit about their gap suffice for the sign in a binary
model. The preceding mark alone may give the wrong sign.

This is a population calculation on constructed probabilities. No recordings,
animals, listeners, forecasts or held-out encounters. It cannot move a
translation check. It addresses the ambiguity exposed in
[#3674](https://github.com/DenisSergeevitch/whales2human/pull/3674) and
[#3803](https://github.com/DenisSergeevitch/whales2human/pull/3803).
Unlike the count audit in [#3813](https://github.com/DenisSergeevitch/whales2human/pull/3813)
or the edits in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974),
we use no verified identity. Prior results and their examples were known.
The proposed identities and candidate constructions were derived before
this check. Testing them is a proof audit, with no sampling inference.

## Model and score

At every true start a stationary irreducible binary Markov chain advances
from role i to j. Conditional on that transition, independently across
steps, draw either a joint miss or a mark. One mark can be a single
detector and its reported binary role, or both detectors and their two
reports. Dependence and errors within a step are unrestricted. Combining
the two lists preserves every retained start once, correctly matched and
ordered. No false starts, clock data, boundary information or memory beyond
the transition. Require eventual detection from either state and a
stationary retained sequence. Sample gaps uniformly by retained index.
Verify whether the two starts were adjacent in truth, counting a single
miss as enough to break adjacency.

Write a and b for the true probabilities 0→1 and 1→0. Target
λ = 1 − a − b. Compare the long-run change fraction 2ab/(a+b) to
2ab/(a+b)² for independent draws from the same true proportions.
Negative λ means excess changes. It need not mean strict alternation,
a change fraction above one half, or a response.

For mark functions X,Y subtract their **separate unconditional means
on the stationary retained list**. Never recenter on verified adjacent
edges. Form g = E[X(t)Y(t+1)], c = E[X(t)Y(t+2)] and
d = E[X(t)Y(t+1) A(t)], where A(t) is the verified adjacency indicator
for the first gap. Use all audited gaps in the denominator of d.
Prediction for every g ≠ 0:

    λ = 1 + (c − g) d / g².

Abstain for g = 0. Include c = 0. Check whether across symbols the
lag-one matrix has rank at most one and the lag-two and audited matrices
are proportional to it. A violation at population precision rejects the
model. For an erroneous bit on a fraction at most ε of gaps, test the
absolute error bound ε max|XY| |c−g|/g² using centered values and fixed
g,c. Withhold the sign if this interval touches zero.

## Exact checks

Run `python3 -I experiments/switch-audit/model/check.py` from the repository
root, Python 3.12 standard library. Use rational arithmetic throughout.
For each transition multiply its probability by the miss probability
to form F and by each mark probability to form D_m. Form the retained
operators by solving (I−F) M_m = D_m, then use their sum Q and its
stationary row w. For marks x,y compute the uncentered cells
w M_x M_y 1, w M_x Q M_y 1 and w M_x D_y 1 before centering. Compare
the answer to λ from the input transition probabilities.

1. Take every a,b from 1/8 through 7/8 in eighths and every assignment
   of four retention probabilities from {1/4, 1/2, 3/4} to 00,01,10,11.
   On retention give left only, right only and both relative weights
   1+2j+i, 2+i and 3+2i+j. A single label is correct about j with
   probability 3/4. When both report, assign relative weights 9,3,3,2
   to both correct, left alone correct, right alone correct, both wrong.
   Check all 64 ordered pairs of mark indicators, including zeros.
   Report total models, scored and abstained pairs, sign counts for
   true and retained eigenvalues, mismatches and failures of the matrix
   restrictions. Include strict alternation (a=b=1) separately with
   the same retention grid.
2. Set J to the two-by-two matrix of halves and K = I−J. For
   k in {−1/4,0}, z in {3/5,11/10} use F = J/2 + (1−z)K and
   D = J/2 + kzK. Check positivity, equal retained laws at fixed k,
   equal distributions of gap lengths and equal preceding-mark audits.
   Use left only, right only, both with probabilities 1/4,1/4,1/2 and
   independently correct labels with probability 3/4 given j. Require
   opposite true signs. Compare to checking both endpoints. For k = 0
   separately test the formula with the reported target chosen jointly
   as i one quarter of the time and j otherwise, before adding independent
   errors. This last variant tests a zero lag-two moment with an informative
   lag-one moment. It need not give identical lists across z.
   Use the indicator that the first available label (left preferred)
   equals one at both ends. Check the bit error bound by flipping one
   percent of verified bits independently and by flipping one percent
   only within the cell where both labels are one.
3. For k = −1/4, z = 3/5 conjugate every true step matrix, including F,
   to S⁻¹ M S with rows of S equal to (99/100,1/100) and (0,1).
   Require nonnegative entries, stochastic total, each detector more
   often right than wrong conditional on the new true transition and a
   report, equal probabilities of every finite string including misses
   by algebra, equal λ and unequal true change fractions. Check all
   length-three strings including joint misses directly as well.

One admissible disagreement disproves the identity. An invalid example,
unequal observable laws, zero contrast or failure to separate the stated
targets defeats the respective construction. Preserve failed tests. Ask
a second analyst to derive the identity and check the decisive cases from
these rules independently. No threshold selection on observed whales.
