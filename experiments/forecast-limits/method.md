# What a forecast could have achieved

[Results](../../theories/failed/forecast-limits.md) · [Run the audit](README.md) · [Study plan](plan.md)

First fix the rows, reference predictions, outcome definition, comparison and
unit of weighting. A failure can come from the pairing, from the available
values or from the scoring design itself. These questions have different
answers even for the same data.

## 1. Bound the score with the answers visible

### One shared weight in #88

Let $r_i$ be B's actual second gap minus its context prediction. Let $s_i$
be A's second gap minus the A median from the same neighbours. Minimize

$$
L(w,\pi)=\frac{1}{1000D}\sum_d\frac{1}{n_d}
\sum_{i\text{ on }d}|r_i-ws_{\pi(i)}|
$$

for microsecond inputs and $D$ equally weighted dates. Permute only within
each recording and ordered role pair. The base error is $L(0,\mathrm{id})$.

For observed order or circular shifts, check the endpoints 0 and 1 and
every in-range $r_i/s_j$ with a nonzero eligible donor. Between consecutive
knots each assignment has affine cost. The pointwise minimum of affine
functions is concave on that interval, so it suffices to check its two ends.
For the 509 rows there are 159 knots in order and 2,255 allowing shifts.
An assignment can change between knots without creating a lower minimum.

For arbitrary bijections and fixed $w$, match sorted residuals with sorted
weighted cues. Crossing two pairs cannot help because for $x\le y$ and
$u\le v$ we have

$$ |x-u|+|y-v|\le |x-v|+|y-u|. $$

Reverse the cue order for negative weights. Each sign now has a convex
piecewise linear objective. For an independent check use the weighted
median of the ratios with weights $|s_i|/n_d$. Zero cues contribute constants.
We separately ran a linear assignment solver at every candidate ratio
without sorting. The 6,518 and 12,489 slopes tested include zero, 1/4,
one and both signs. All minima agreed exactly in integer units.

**Certificate.** Multiply both coordinates in a date by the least common
multiple of date sizes divided by $n_d$. Call the scaled values $R,S$.
For integers $|z_i|\le K$, and slope magnitude $a/b$ with $b>0$,

$$ K\sum |bR_i-aS_i|\ge b\sum z_iR_i-a\sum z_iS_i. $$

At the optimum use the sign of each residual times $K$ and set the
coefficient at the one zero residual to cancel $\sum z_i S_i$. The bound
then holds at every slope of that sign. Equality at the witness proves
sharpness. Check both signs. [Transport.lean](proof/Transport.lean) proves
the assignment and bound for lists. The generated modules check the
numerical witnesses. Continuity extends the rational result to real
weights for each of the finitely many assignments. No claim covers
clipping, refitting the history model or exchanging cues between groups.

### One use of each gap in #308

Fix each target's two B gaps. Column $j$ supplies A's actual gap.
Choose the nearer B gap, retaining the opening on ties. The error matrix
$C_{ij}$ uses integer microseconds. A row minimum permits unlimited reuse.
A one-to-one assignment must also respect the column counts. We compute
a minimum assignment with the Hungarian method and check integer prices
$u_i+v_j\le C_{ij}$ for every cell, with equality on the chosen pairs.
Every bijection pays at least the sum of these prices.
[Selector.lean](proof/Selector.lean) proves that inequality for the
nearest-gap rule. The generated Discrete module checks the 509-row
witness. Its exact gain against context is 300304958579/154053900000 ms.

**Stress check.** For fixed forecasts $p,q$, the gain $|t-p|-|t-q|$ is
constant outside the interval between the forecasts and monotone inside.
Choose the better endpoint of the allowed target range for every
target-donor cell, then solve the assignment. Each row gets one donor, so
these row choices can be realized together under independent perturbations.
This calculation is separate from the nominal Lean certificate.

## 2. Bound a test before seeing outcomes

The [#2 plan](../recipient-plan.md#comparison-challenges-and-stop-rule)
asks for a Brier gain of at least 0.01, positive gains when dropping
each date and a rotation tail at most 0.05. Freeze the eligible rows,
base probabilities and nonnegative weights. With a fast indicator $x_i$,
binary departure $y_i$ and boost $q_i>p_i$, write the gain as

$$
G(x,y)=\sum_i x_i c_i(y_i),\quad
c_i(y)=w_i(q_i-p_i)(2y-p_i-q_i).
$$

**One witness suffices.** Set $y=x$. For any competing assignment $z$,
the coefficient of $c_i(y_i)$ in the score difference is $x_i-z_i$.
It is nonnegative when $x_i=1$ and nonpositive otherwise. Thus one
outcome vector maximizes all leads, the gain and each fixed deletion
score at once. It minimizes the number of leads at most a fixed tolerance.
Failure of any of those gates at this witness rules out joint success
for all free binary responses. See [Attain.lean](proof/Attain.lean).

With strictly positive weights, strict boosts and exact comparisons,
only unchanged masks tie at the witness. Under independent whole-block
cyclic shifts, let $r_d$ be the smallest positive shift returning the
word on date $d$. There are $r_d$ distinct words with equal multiplicity.
The smallest inclusive upper tail is $1/\prod r_d$. The same count can
overstate the possibilities if outcomes must be shared. For example,
if all rows on each date have one outcome and equal base probability,
all shifts tie. For nonzero tolerance evaluate the witness directly.

**Size alone can rule out a test.** The observed shift counts, so 0.05
requires at least 20 placements. For block sizes summing to $N$,
$(\prod n_d)^3\le3^N$ follows from $n^3\le3^n$. Check 1 through 4
then use $n\le3(n-3)$ for $n\ge5$. Eight rows give at most 18
placements (attained at 2, 3, 3). Three dates each with 100, the string
for fast, slow, slow, give 27 placements. At $p=1/22$, $q=2/23$ and
$y=x$, the gain is 6615/256036 on every date and the tail is 1/27.
This is a minimum for possible success under this design. Real power
also depends on event frequencies, dependence and effect size.
[Counts.lean](proof/Counts.lean) and [WhaleAudit.lean](proof/WhaleAudit.lean)
check the size limit and witness.

The actual [six windows](../../theories/current/one-minute-departure.md)
had words 00, 000 and 0. The gain is zero for every outcome. Only
after observing six negatives can we also say the entire baseline loss
available to recover was 1/484. The alternate tag's single fast row
was alone on a date. Removing the date eliminates all possible gain.

## 3. What transfers to other controls?

For a sum of fixed block scores over a Cartesian product of transformations,
global maximizers choose a maximum in every block. Multiply the counts
of local maximizing shifts. Score ties can be more frequent than label
ties. On 24 April in #88 both six-row cue lists have period six, but an
entire block ties, giving six optimal shifts out of 36.

- **[W03](../../discoveries/paired-starts.md).** Condition on each record's
  count of joint changes, zero or one. Every allowed placement is a
  rotation. At 250 ms the five counts of optimal phases are 2, 2, 1, 1, 1.
  At 300 ms they are 2, 2, 2, 1, 3. Both cutoffs capture all three joint
  events. The smallest tails are therefore 4/252 and 24/252. Without
  26 March 2015 or 20 May 2018 the 250 ms floor becomes 1/6 or 2/21.
  [#221](https://github.com/DenisSergeevitch/whales2human/pull/221)
  already examined the cutoffs and overlapping histories. This adds
  conditional minima and leaves the acoustic arrival argument unchanged.
- **[#37](../../theories/current/entry-motion.md).** At fixed training,
  only two transfer recordings change labels under rotation. Their sizes
  are two and five. Ten distinct assignments give a minimum tail of 1/10.
  The published 2/10 and 0.033 with training also rotated answer different
  questions. Both were already reported by the authors.
- **[#1](../../theories/failed/fast-listener.md).** Refit the ridge model
  at every shift as the original code does. Among all 5,460 combinations,
  2,503 match or exceed the actual gain within the source tolerance.
  Even the largest gain, 0.006213, is below 0.01. This is conditional
  on observed targets. Changing the outcomes changes the fitted forecasts.
- **[#18](../../theories/failed/acceleration.md).** Fixed training permits
  additive scoring. Remove duplicate rotations with identical multiplicity
  within each block. Split the 18 moving blocks into two sets. Sort each
  half's partial sums and count complementary pairs by binary search.
  Use the stored double-precision block contributions as exact fractions.
  Rounding each change down on a grid of step $2^{-64}$ loses less than
  one tick per block. Both integer enclosures give 247319797069493 of
  477847258398720 at tolerance $10^{-12}$, or 0.517571. The published
  Monte Carlo result was 0.5086. Last digits can depend on the numerical
  platform. The negative interpretation stands.

## Scope and prior work

These are finite score comparisons. An exact count is a calibrated
statistical test only under the required null symmetry. Shared windows,
serial dependence and threshold selection need separate justification.
These analyses reuse recordings. They provide no additional independent
whales or evidence for a translation.

[Minimum attainable significance, group tests, sorted matching and
assignment duality](../../SOURCES.md#s346m-forecast-limits) are established methods.
[#57](https://github.com/DenisSergeevitch/whales2human/pull/57) examines sound paths.
[#248](https://github.com/DenisSergeevitch/whales2human/pull/248) optimizes over disjoint
pairs. Here we hold the selected rows fixed and constrain which cues can
be allocated to those rows. The contribution is the
joint witness for this scoring rule and the constrained limits and
counterexamples on these particular forecasts. We found no direct
precedent for these numerical results in the studies checked. We do
not claim priority for the general mathematical tools.
