# Collision tests and the cost of a timing-only decision

T-4102 · [Derivation](proof.md) · [Plan and replay](README.md) ·
[Sources](../../SOURCES.md#s4102m-unmarked-gaps)

## A mixture in which every plain-time moment is positive

Take balanced true chains with λ = −1/2 and +1/2. Keep the first role
with probability 1/2, the second always. Intervals are three clock units
and each timestamp is shifted independently by −1 or +1 with equal
probability. Draw the repeating regime in three windows out of four
in probability, independently by window.

| True λ | Retained κ | Raw lag-two / lag-one covariance, elapsed time | Same ratio for 2^(−gap) |
| ---: | ---: | ---: | ---: |
| −1/2 | −2/7 | 16/287 | 25/1519 |
| +1/2 | 2/5 | −16/85 | −245/11929 |

**Both raw ratios have the wrong sign.** For elapsed time the shared
timestamp contributes −1 to lag-one covariance and nothing at lag two.
For the exponential score the shared error cancels inside the product
of adjacent scores. Disjoint products instead get the square of the
one-gap correction 25/16. Both checks are reproduced with a second
implementation that carries the clock error in the state.

The four ordinary elapsed-time difference moments are approximately
0.01528, 0.01933, 0.003956 and 0.002662. All are positive. Their
two-by-two determinant is −20155392/64339296875. For the exponential
score the first moment is negative and the next three positive.
The determinant is −375/334575173632. Both give the roots −2/7 and
2/5. For the plain score the recovered weighted masses are 162/2401
and 54/625. They differ from the generating proportions 1/4 and 3/4.
These are constructed calculations with no sampling noise.

The four-factor extension gives the same two roots. The polynomial
x²−4x/35−4/35 has zero squared residual for both scores. For bounded
scores with jitter, the share lower bounds are only about 0.00000070
and 0.00000239. They would be poor prevalence estimates.

## What breaks the two-factor test?

Use complete observation, no jitter, balanced roles and λ=1/2.
Durations are three for both repeats, one on 1→2 and five on 2→1.
The first elapsed-time moment is −1/32 despite excess repeats.
Combine this with the ordinary repeating regime of the first example
without jitter. The two-factor determinant is negative for **any**
strict mixture of the two, since it is the product of two opposite
signed masses times positive roots and their squared separation.

The time series in the directed example is itself reversible. Reverse
the path and exchange both role labels. The balanced path probability
and every assigned duration in reverse order are preserved. A test
for reversibility of the observed clock therefore cannot guarantee
symmetric transition times.

This example does not fool the four-factor rule. Its mixture has a
positive signed determinant and roots 2/5 and 1/2. Both are positive.
The [four-factor calculation](four.py) takes an equal mixture here,
and the [separate check](verify.py) uses 3/4 for the ordinary regime.

## The stronger rule can also fail if registration changes

The loss example from [#4092](https://github.com/DenisSergeevitch/whales2human/pull/4092)
has constant miss chance 1/2. With constant true durations it yields
the same iid geometric gap law for opposite true signs. That case
carries zero timing weight. Here is a stronger collision from the
independent check, with informative gaps and identical **whole** laws.

Take Q with rows (1/4,3/4) and (1/2,1/2). Give repeats duration 3
and changes duration 1, denoted by d_ij.

* A retains every start. Its true transition is Q, with λ=−1/4.
  A transition i→j takes 3n+d_ij with probability 2^(−n−1), n≥0.
* B has F=I/2 and D=Q/2. Its true transition is (I+Q)/2, with
  λ=3/8. Each true edge takes the deterministic duration d_ij.
  A miss can only occur on a repeat.

From retained role i, both mechanisms give joint probability
Q_ij 2^(−n−1) for the next retained role j and the same elapsed time.
Multiplication gives identical retained times and roles at every length.
Both true duration laws are symmetric and independent of registration
given the role path. Only the retention assumption changes. Even
perfect knowledge of retained labels cannot distinguish these two
chains. A transition-sensitive design needs other checks, for instance
the [gap audit](https://github.com/DenisSergeevitch/whales2human/pull/4094).

A single caller with two internal activity states could generate either
clock by giving those states the role dynamics. These calculations
cannot decide how many callers there are. Nor can timing establish
communicative intent or rule out a common physical driver.

## Why three pair moments need not be enough

Use roots ±r with r either 1/4 or 1/2 and mixing probabilities 1/2
for both components. The same retention (1/2,1) and balanced true
chains with λ = 3κ/(2+κ) realize each retained κ. There is no jitter
in this construction. For plain time give each component constant
true step 1/[κ²(1−κ)]. The conditional mean difference in retained
gaps has magnitude 1/|κ(1−κ)|. The retained shares are 1/3 and 2/3.
Thus the moments are (0,2/9,0,2r²/9). The first three coincide.

For bounded scores multiply the desired contrast by ε=1/1000.
With z the true-step score, the difference between state-specific
expected scores in second-minus-first order is

    λ z (1−z) / [2(1−z(1+λ)/4)].

At z=0 its continuous extension is zero and at z=1/2 it overshoots
ε/[κ(1−κ)] in magnitude with the right sign at all four roots.
Choosing the intermediate z and duration −log₂ z therefore multiplies
all four moments above by ε². The fourth remains different.

[check.py](check.py) also matches the first three **actual bounded
mixture moments** of the jitter example with roots −1/4 and
69358867/190839355. It solves for the weighted masses and tests the
new fourth moment. For a balanced component with complete retention,
mixing probability 1/2, and repeat scores separated by d around a
common switch score, the weight is (1−κ²)² d²/32 before jitter.
For the same ±1 timing errors set switch score 1/8 and repeat scores
1/8 ± d/2 after multiplying the clean contrast d by 16/25.
Both adjusted contrasts are below 0.06, keeping true durations above
two. These are moment collisions, without equality of complete clocks.

## Sufficient independent windows

For either bounded-score design, let x_j be the signed per-window
contribution to m_j or s_j. Use

    V(t) = x₁ + 2t x₂ + t² x₃,     |V(t)| ≤ (1+|t|)² = B(t).

Test a negative mean for t=−5/2 and a positive one for t=7/2.
These directions were fixed for the artificial mixture. A decision
requires **both** one-sided sample means to exceed their respective
signed thresholds B(t) sqrt[2 log(40)/N]. With N independent windows
the [Hoeffding bound](https://doi.org/10.1080/01621459.1963.10500830)
gives at most 1/40 for each wrong direction. To bound each missed
decision by 0.1 in the specified mixture it suffices to have

    N > [(√(2 log 40)+√(2 log 10)) B(t) / |E V(t)|]²

for both witnesses. Both primary scripts round the numerator constant
up to 4.87. With jitter, the larger sufficient N for the two-factor
design is **168,667,106,996**, and for four factors it is
**190,543,733,470,535,142,914**. The second program for the two-factor
case gives 168,125,110,926 with the unrounded constant and
150,072,170,320 if each direction is tested at 0.05. The latter is
valid for the combined decision because at least one directional
null holds whenever the combined conclusion is false.

These conservative bounds are not lower limits. They do show that this
particular guarantee is unusable on the project's existing archive.
Each design has its own assumptions and error budget. Selecting one
after seeing which rejects has no such joint guarantee. The calculations
give neither independence of consecutive windows nor permission to
pool a recording across a change of regime.
