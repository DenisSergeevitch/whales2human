# T-804 · A time bound for a fitted pairing

[Result](../../theories/failed/cue-timing.md) · [Commands](README.md) ·
[Exploratory plan](plan.md) · [Later restriction check](clock-plan.md)

## What this adds

The [#88 forecast](../../theories/failed/third-click.md) defines the
observations. [#346](https://github.com/astandrik/whales2human/blob/e901ff0793573b0d3c518e4d20d1fe8308b2726c/theories/failed/forecast-limits.md)
varies the assignment with one common weight.
[#499](https://github.com/GusevV1987/whales2human/blob/2e985046da37030a50aaeb9329117b09a5a784d9/theories/failed/third-shape.md)
varies the curve at a fixed assignment. Both limits stand. Here we let
both vary and bound how much future information is required. The
timestamp of a **necessary** assignment at the boundary points back
to a particular near-coincidence in the source table.

Unpaired monotone regression has a literature. Rigollet and Weed and
Balabdaoui, Doss and Durot study estimation from unordered observations.
Jordan, Mühlemann and Ziegel work with ordered level sets in isotonic
regression. See [S804M](../../SOURCES.md#s804m-monotone-regression).
We make no priority claim for sorting, level sets, matching or the
general regression problem. Our question fixes the observations and
their date weights, allows only within-block moves, clips each forecast
around its own baseline, and asks for the smallest lead permitting an
observed saving. The calculation and its interpretation are the
contribution on these data. There are no new encounters.

Related work on these same targets includes
[@TeaOwl's #156](../../theories/failed/timing-risk.md) on warning of a
large error and [@Shalimov04's #308](https://github.com/DenisSergeevitch/whales2human/pull/308)
on selecting one of two rhythms. The 1.949 ms bound in #346 refers to
that selector. We use only the additive branch. Adjacent questions
include [#44](https://github.com/DenisSergeevitch/whales2human/pull/44)
on subsequent gaps from click three, [#383](https://github.com/DenisSergeevitch/whales2human/pull/383)
on whether a cue preceded a start at two recorders,
[#535](https://github.com/DenisSergeevitch/whales2human/pull/535)
on sex-conditioned pace and [#538](https://github.com/DenisSergeevitch/whales2human/pull/538)
on two returns with an audio check. Shared archives do not make
these additional replications.

## Score and witnesses

Follow [the original plan](../third-click-plan.md). Within each
recording and ordered pair of roles, target $i$ keeps its context
$b_i$ and outcome $y_i=B3_i-B2_i$. A bijection $\pi$ assigns a precomputed
deviation $x_{\pi(i)}$. Each deviation subtracts the median second
A gap of the same 15 neighbours used for that donor's B forecast.
No neighbour is recomputed using the new partner.

For $D$ dates of sizes $n_d$, set $M=\operatorname{lcm}_d n_d$,
$w_i=M/n_{d(i)}$, $L=15000$, $H=600000$ in integer microseconds.
Write $P_i(z)=\min(H,\max(L,b_i+z))$. The gain in ms is

$$
G(f,\pi)=\frac{\sum_i w_i\bigl(|y_i-b_i|-|y_i-P_i(f(x_{\pi(i)}))|\bigr)}
{1000MD}.
$$

We optimize one nondecreasing $f$ with $f(0)=0$. Reversing the order
of $x$ handles the nonincreasing case. A separate fit drops the anchor.

* Fixed pairing. Between successive values of $0,L-b_i,y_i-b_i,H-b_i$
  every loss is affine. A plateau can move to a breakpoint or its next
  neighbour without a loss increase. Optimize over this grid in cue order
  with a running prefix maximum. Equal cues share a value. For training,
  prefer the smallest magnitude at the furthest knot, then work inwards
  separately on each side of zero, as in #499. Predict with the nearest
  knot on that side no farther from zero than the query.
* Without clipping, sort the signed cues and residuals $y_i-b_i$
  together in each block. Swapping an inversion cannot increase absolute
  loss. For a fixed sign of the common linear weight take a weighted
  median of $(y_i-b_i)/x_{\pi(i)}$ with weights $w_i|x_{\pi(i)}|$,
  projected onto that half-line. Terms at zero are constant. Compare
  the two signs. This reproduces the unclipped linear row in #346.
* For a single step, the number $k$ of active cues in each block is
  determined by the threshold. Choose the $k$ largest changes in loss
  in that block at each proposed height, including negative changes
  when necessary. On each grid interval a maximum of affine gains
  attains its maximum at an endpoint. Try both signs of a step away
  from zero. Break ties by smaller magnitude, larger absolute threshold,
  then the positive side. The 509-case optimum adds 23.581 ms for
  $x\ge33.708$ ms, affecting 141 slots. That same step saves 1.318 ms
  on recorded pairs. Optimizing it on recorded pairs saves 1.413 ms.

## Clipping and the joint upper bound

Clipping can break the sorting argument. In microseconds, take
$b=(115000,16000)$, $y=(113000,15000)$ and ordered adjustments
$(-50000,-1000)$. The ordered assignment costs 48,000 in total after
clipping. The crossed assignment costs 1,000. A rank fit therefore needs a separate optimality check.

At level $t$ the slope $c_i(t)$ of the gain for row $i$ is +1 between
$L-b_i$ and $y_i-b_i$, −1 between $y_i-b_i$ and $H-b_i$, and zero outside.
Endpoints have measure zero. For any adjustments $z_i$ the gain numerator is

$$
\int\sum_i w_i c_i(t)
\bigl(\mathbf{1}_{z_i\ge t}-\mathbf{1}_{0\ge t}\bigr)\,dt .
$$

Split at the grid above. On each layer the active donors form a suffix
of the cue order. Respect ties and the anchor. For any global suffix with
$k$ donors in a block, the unrestricted best slope sum is the sum of the
$k$ largest slopes there. The weights are equal within each block.
[The layer solver](layers.py) also requires that active suffixes shrink
as the level rises. It optimizes these nested cuts by dynamic programming.

Different layers can still use incompatible assignments of those donors.
Hence the result is an upper bound. Separately verify **one** curve and
**one** legal permutation. On the 509 cases a rank assignment attains
exactly the same numerator, $454868452894$ over $154053900000$.
It moves 377 cues, 190 from the future. These counts describe this
witness only. The best increasing fit with a free intercept gives
$456843573206$ over the same denominator. The upper bound for either
decreasing variant is 1.112 ms, rounded up. Thus it cannot change
which direction wins.

## The lead test

Order each block by decision $t_i=B2_i$. Release the donor at $s_j=B2_j$,
or optimistically at $A3_j$ although the donor's neighbour context then
needs information still to come. Each original pair satisfies $s_i\le t_i$.
The identity is the **only** on-time permutation exactly when
$s_j>t_i$ for every $j>i$. Necessity follows because a violation permits
swapping $i,j$. Sufficiency follows by induction. All three tables
pass this check.

For lead $h$, require $s_{\pi(i)}\le t_i+h$. For a fixed suffix, label
donors high or low. On every chronological prefix the numbers assigned
high and low must each fit their respective supplies by the last deadline.
This is sufficient for one layer. Issue each label's donors in release
order. When total supply equals the length of a prefix it is closed.
The local dynamic program tracks the number of high assignments after
each target. Its increments as the suffix grows replace the sorted
slopes in the global bound.

[The decision test](lead.py) accepts a feasible witness reaching 2 ms.
It rejects only when the upper bound is strictly below 2. If neither
settles it, branch on every allowed donor of one target in a block
where the layers disagree. Each branch fixes a further pair. Candidate
leads are zero and the positive release differences. Feasibility is
monotone in $h$. The final check also tests $h-1$ on the integer grid.

| Slots, zero anchor | Release | First sufficient h, µs | Upper at h−1, ms | Feasible at h, ms |
|---|---|---:|---:|---:|
| 509 | B2 | 15,888,162 | 1.997216 | 2.092592 |
| 509 | A3 | 15,247,344 | 1.996338 | 2.096149 |
| 509 with 1845 fixed | B2 | 17,254,383 | 1.997216 | 2.010164 |
| 509 with 1845 fixed | A3 | 16,667,317 | 1.999127 | 2.002881 |
| 509 with 83 fixed | B2 | 31,674,595 | 1.999815 | 2.006629 |
| 509 with 83 fixed | A3 | 28,660,339 | 1.999815 | 2.006629 |
| 426 retained | B2 | 12,173,392 | 1.931456 | 2.069156 |
| 426 retained | A3 | 9,345,470 | 1.930495 | 2.068195 |

The time boundary is exact on the rounded table. The example at that
time need not maximize the score. For the first row the integer upper
and witness numerators are 307678841028 and 322371916931 against
308107800000 required. The only new edge is B1851 to B1845.
Its release gap is measured relative to B1845's second click.
If it were unused the same solution would work a microsecond earlier.
This proves necessity **at this lead**, without asserting that the edge
is enough on its own. [The restrictions](restriction.py) turn each
fixed slot into a singleton. They preserve all context estimates.

The original trial searched by the quality of one fitted witness.
An OpenResearch check found a three-slot example where this skipped the
first success and the final check stopped certification. The corrected
predicate above finds the earlier success in both anchor modes.
See `future_counterexample` in [tests.py](tests.py). This correction
left the data boundaries unchanged.

## Two slots

The joint optimum must weakly improve on either restricted optimum
when the allowed rules are nested. Crossing 2 ms only in the joint fit
does not determine the sign of the interaction of the four maxima.
Use $b=L=0$, $H=12$, cues $(6,3)$, release and decision times $(0,10)$
in ms. Take $0\le w\le1$ or a nondecreasing anchored curve, either in
recorded order or with a swap allowed.

| Targets | Weight | Weight + swap | Curve | Curve + swap | Difference of gains from swapping |
|---|---:|---:|---:|---:|---:|
| (0, 6) | 0 | 1.5 | 0 | 3 | +1.5 |
| (1.8, 2.4) | 1.35 | 1.8 | 1.8 | 2.1 | −0.15 |

Either opposite ordering can arise when the two orders are chosen by
independent fair coins. Reversing the cues preserves the joint maximum
but changes the required lead from 10 to 0. The check `crossing_control`
translates both examples to the actual lower horizon and enumerates
both assignments and all knots. On the data, the difference of gains
from reassignment is +0.645 ms for the two unclipped rows. It describes
what fitting can do on this table.

## Other checks

* The held-date fit sorts **training** cues and residuals only. Each
  inner date and the outer date are absent when its neighbours are
  formed. No optimality claim about training under clipping is needed.
  The scored rule uses the real deviation on the held date. It must
  save 2 ms over context, beat repetition and the quarter update, and
  stay positive on all date omissions. The common-curve ceiling is
  not an upper bound for arbitrary fold-specific learning procedures.
* Holding the optimal curve fixed, recorded pairs save 0.909 ms.
  Reassignment adds 2.043 ms. Its increment on 24 April is zero. On
  2 March it changes −7.691 to +0.098 ms. The mean under uniform
  within-block permutations is −0.052 ms by averaging each target over
  its donors. Reoptimizing over all assignments absorbs any preliminary
  permutation by composition. All 32 shuffles recovered the same
  rank-aligned inputs. Neither check assumes exchangeability or gives
  a significance test.
* If reuse is allowed, choosing among past and current cues with the
  answers gives a feasible 5.162 ms saving using 314 distinct cues.
  No upper bound is claimed. The forecast control takes the lower
  median of this available history using the same transform in training.
* With the original 509 targets, [budget.py](budget.py) limits either
  the number of transpositions or the number of rows receiving a cue
  from a later index. At one cut let $D_j$ be assigned high count minus
  original high count in prefix $j$, including the empty prefix. The
  fewest future donors equal $\max D-\min D$. Each label needs its
  maximum prefix deficit $d$ from the future. Set aside its first $d$
  targets, give its remaining targets successive donors in order, then
  use the leftovers on the set-aside targets. For swaps, pair high-to-low
  and low-to-high mismatches. Each pair costs one exchange.
* For a budget $m$ the prefix path lies in some strip
  $[-a,m-a]$, $0\le a\le m$. Optimize the slope in each strip with
  both endpoints zero. For swaps use the most profitable high/low
  exchanges. To bound how budgets split among blocks, allow any subset
  of nonnegative successive increments of these optima, even skipping
  predecessors. At a search node the largest remaining increments at
  each cut separately bound every completion. Relax nesting here. Report
  a maximum only if one actual permutation and curve match the bound.
  Rounded to six places, the maximum with six swaps through zero is 1.995161 ms. Seven achieve
  2.023703. The maximum with five future donors is 1.954498. Six attain
  2.006672 via chains. With a free intercept both minima are six.
  The count and time minima are separate optimizations.
* [bounded.py](bounded.py) limits the absolute slope to $1/d$ for
  $d=4,2,1$, with and without monotonicity. Scale the vertical axis by
  $d$. Knot bounds and adjacent difference constraints are then integral.
  A connected fractional component of tight constraints can slide to a knot
  or another tight constraint without loss. Use sliding maxima, prefer
  smaller magnitudes then smaller values from the outside in, interpolate
  linearly and hold the endpoints constant. Across current, rank-trained
  and lower-median inputs the best of 18 held-date gains was +0.302 ms.
  Removing a date reversed its sign. This comparison is exploratory.
* [noise.py](noise.py) varies each original deviation and target
  independently in intervals, holding neighbours and pairs fixed.
  Compare both errors at the same adjusted target. The favourable target
  endpoint depends on the sign of the correction. When both signs matter,
  enumerate the first positive choice and the unresolved overlapping
  intervals. Non-overlapping later intervals cannot require a negative
  correction. Zero gives equal gain at either endpoint. For a fixed target,
  loss is its distance to the interval of predictions at the two cue
  endpoints. One monotone linear interpolant between successive knots
  realizes all projections, allowing fractional adjusted inputs.
  With a free intercept, ±1 ms on **both** axes permits 1.862 ms on
  509 and 2.069 ms on 426. The first whole-µs budgets are 1,199 and
  840 respectively. With the anchor they are 1,264 and 905. These are
  sensitivity limits on derived quantities. They do not estimate annotation
  precision or model shared errors in the underlying clicks.
