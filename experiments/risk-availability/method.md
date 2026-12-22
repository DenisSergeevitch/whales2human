# T-1301 · Separating availability, calibration and coverage

[Results](../../theories/failed/risk-availability.md) · [Replay](README.md) · [Plan and order of the exploratory checks](plan.md)

## Contribution and overlap

The contribution is a comparison on a common decision roster, a time bound for reassigning binary warnings, and a decomposition of the apparent success when a recorder change removes a test date. All targets come from [S01](../../SOURCES.md#s01-dominica-dialogues). We make no claim of priority for Brier loss, matching, shrinkage, isotonic fitting or calibration.

| Earlier work | What carries over | What we change |
|---|---|---|
| [#88](../../theories/failed/third-click.md), @GusevV1987 | Triples, decision at B2, distance and forecast of the B gap | Score the probability that its absolute error exceeds 30 ms. |
| [#156](../../theories/failed/timing-risk.md), @TeaOwl | Binary event, flag, baseline, smoothing and rotations | Keep the continuous distance from the flag boundary. Check what the current A3 adds. |
| [#346](../../theories/failed/forecast-limits.md), @astandrik | One assignment per cue within recording and ordered role pair | Move binary flags while preserving both risk choices at each target. The linear time criterion and the #308 two-rhythm selector are different. |
| [#499](../../theories/failed/third-shape.md), @GusevV1987 and [#804](../../theories/failed/cue-timing.md), @astandrik | Shape constraints, conditional on time of arrival, and nested training | Squared probability loss has interior optima and a different release boundary. We do not use #804's 106-case transfer. |
| [#932](../../theories/failed/risk-bound.md), @weals-theater | Weights by flag and cell size, 509 earlier, 133 main later, 74 alternate. The missing 133a date was already documented. | Optimize assignment and weights jointly. Fit a step on earlier dates. Cross all eight views and compare on shared dates. |

The 509 development cases are the same decisions used for the timing tests in #346 and #804. Their 106-case comparison on three dates used S19A and S04. The later cases here are the S01 decisions from #932. A change of metric supplies no new encounter.

Other studies use overlapping material or related forecasts. [#44](../../discoveries/watkins-pace.md) predicts two later gaps at click three within one coda. [#1031](../margin-timing.md) separates who starts first from when each role starts. Other Brier studies distinguish different events. [#241](https://github.com/DenisSergeevitch/whales2human/pull/241) studies an empty window. [#999](https://github.com/DenisSergeevitch/whales2human/pull/999) bounds the gain for a change of opening. [#1089](https://github.com/DenisSergeevitch/whales2human/pull/1089) tests reversals of pace. [#538](https://github.com/DenisSergeevitch/whales2human/pull/538) used two returns to test a shift in timing and checked caller assignment. [#1214](https://github.com/DenisSergeevitch/whales2human/pull/1214) asks which links between recorders can be recovered from the past. Our recorder comparison scores each view separately and needs no cross-tag alignment.

Dimitriadis, Gneiting and Jordan use isotonic regression in evaluating probability calibration. The calibration controls below use monotone least squares. They do not estimate the full CORP decomposition. See [S1301M](../../SOURCES.md#s1301m-probability-calibration) and [the earlier monotone regression references](../../SOURCES.md#s804m-monotone-regression).

## Later overlap check with #1305

[@mansurkadimov's #1305](https://github.com/DenisSergeevitch/whales2human/pull/1305) also scores a
warning at B2 with a .005 Brier target. It uses a factor of at least
1.25 between the two opening gaps to predict a factor of at least 1.20
between B's opening and next gap, in either direction. Here the event
is an error above 30 ms against an other-date prediction.

We saw its [S01 results](https://github.com/mansurkadimov/whales2human/blob/8f5506990fdbe4005a85dfed8a6ef713a7d3096a/theories/failed/mismatch-risk.md)
after this study's first public plan and before counting shared rows.
All seven development dates coincide. The 29 April 2014 views differ
(sw119a here, sw119b there). For a descriptive overlap check, reconstruct
their 261 scored S01 turns and match our 509 by exact B row. Check P
and A as well. Count both events, each alone and neither. Count any
other tag on the same date as a shared date even without a row match.
Do not pool forecasts, train on the different tag or change either event.
The separate sw103a transfer in #1305 is outside this comparison.

The [check](overlap.py) uses the exact printed S01 times for #1305,
including its 2 ms screen for contested marks. It finds 263 decisions,
two contested third marks and 261 scored returns. **253 of 261** have the
same B, P and A rows here. In development date order the shared counts
are 15, 11, 0, 143, 24, 36 and 24. A tag change prevents a row match on
29 April. The other five unmatched returns are on 2 and 26 March.

| Same 253 triples | Rhythm changed in #1305 | Rhythm held in #1305 | Total |
|---|---:|---:|---:|
| Miss above 30 ms | 21 | 50 | 71 |
| Within 30 ms | 9 | 173 | 182 |
| Total | 30 | 223 | 253 |

The two event definitions disagree on **59 of 253** returns. The 21 at
top left is a count of two observed events. The 21 flagged changes
reported by #1305 use a warning and an event on its own 261 returns.
A joint analysis would need to keep the same date groups and score
the two targets separately.

## One risk per decision

Keep the same local A, B and previous B-role coda P, [eligibility and matching scales](../third-click-plan.md) as #88. B has already begun. Match B's first gap, P's first two gaps, A's first gap, two start lags and activity. Choose 15 nearest eligible neighbours from other dates. Break ties by original CSV row. With gap measured from click two to three, use the same neighbours to calculate

- the median B gap, the centre for the strict 30 ms miss event $Y$,
- the baseline $p$, the fraction of neighbours outside that band around their own group median,
- the median A gap and its median absolute deviation (MAD),
- $x$, the absolute deviation of the query's A gap from that median, minus MAD. Its flag is $z=1$ if $x>0$, otherwise zero.

Let $d_{iz}$ be the miss fraction among neighbours with flag $z$ less the baseline $p_i$, or zero for an empty cell. Recompute all neighbour flags using the centre and MAD of this query. The original adjustment is $w_z d_{iz}$ with $w_z=n_z/(n_z+5)$. We keep that map at **the target** when moving flags. Moving a donor's probability would also move context.

Write $e_i=Y_i-p_i$ and $\lambda_i=1/(D n_{day(i)})$ for $D$ dates with $n_{day(i)}$ cases on this date. For corrections $a_i$ after clipping probabilities to $[0,1]$, Brier saving is

$$
G=\sum_i\lambda_i\left[e_i^2-(e_i-a_i)^2\right]
=\sum_i\lambda_i(2e_i a_i-a_i^2).
$$

#932 gives a separate weight to each (flag, cell size). For a fixed assignment, take the ratio of the weighted sums of $e_i d_{iz}$ and $d_{iz}^2$ in that cell and clip it to $[0,1]$. Use zero for a zero denominator. This recovers the bound on recorded pairs. A different weight per **date** as well could save .007697 on the earlier cases. The original scope matters.

## What hindsight can buy

| Largest Brier saving with test outcomes visible | 509 earlier | 133 main later | 74 alternate |
|---|---:|---:|---:|
| Recorded flags, #932 weights | .001461830 | .000001405 | .000034903 |
| Reassigned flags, #156 weights | .017296 | .005437 | .002232 |
| Reassigned flags and #932 weights | .021981 | .007623 | .004168 |
| One nondecreasing correction to p from x, through zero, recorded order | .003531 | .009626 | .013671 |
| One nondecreasing calibration of p alone | .004320 | .018756 | .025039 |
| Two such calibrations, split by the recorded flag | .010652 | .020295 | .025432 |

The last two fits change the dependence on p. The ability to cross the threshold when fitting p alone on later outcomes illustrates why these maxima cannot establish information in A. With past or current flag reuse and the answer deciding which to take, the original smoothing allows .012887, .003800 and .001389 respectively.

### Binary pairing and weights

For fixed weights and $k$ available ones, take the $k$ largest differences between the gains for 1 and 0 in the block. Include negative differences when necessary. With weights free, 508 earlier queries and all later ones split the 15 neighbours into 8 ordinary and 7 unusual. Thus $8d_{i0}+7d_{i1}=0$. Put $u=w_1$, $v=7w_0/8$, and $d_i=d_{i1}$. The advantage of assigning a one is

$$
(u+v)[2e_i d_i-(u-v)d_i^2].
$$

The first factor is common and nonnegative. For each feasible binary assignment the remaining sum is a line in $t=u-v$ on $[-7/8,1]$, using the date weights. On S01 row 678 the split is 9/6 because a neighbour ties at the threshold. Try both flags there, adjusting the remaining inventory. Its two weight keys are distinct from those of the ordinary rows. [The solver](transport.py) branches on all such exceptions even in training subsets.

Find maximizing lines at the endpoints of the interval. If they differ, optimize at their intersection. A third line strictly above it divides the search into two smaller searches. Otherwise the two endpoint lines dominate by affinity on their respective sides. For each retained assignment refit the weights over their entire domain. This cannot exceed the joint optimum because every candidate is feasible. At any optimal weights a retained assignment ties or improves the chosen assignment. The case $u+v=0$ gives identical ordinary-row gains. These observations prove equality.

[The second solver](check_binary.py) instead uses one representative **inside** every interval between crossings of row lines. Taking only crossing points with a fixed tie choice can miss the optimum. It reconstructs each quadratic from the actual losses at 0, 1/2 and 1. Its 24 intervals on the earlier panel give the same optimum and verify both sides of the B2 boundary.

### When is the assigned flag available?

Use target B2 as decision time. The donor's full flag needs the donor's B2 context. Also check an optimistic release at its A3. Among 3,003, 170 and 91 pairs respectively, even the nearest later A3 follows the earlier B3 by 325.579, 316.852 and 199.082 ms. With no extra inputs, skips or reuse, chronological donor ranks cannot exceed target ranks. Their sums agree, so they match point by point.

Allow lead $h$. For each chronological prefix of length $j$ let $R_0,R_1$ count the zero and one donors available at its last deadline. The number $b_j$ of assigned ones must satisfy $j-R_0\le b_j\le R_1$. This suffices because the earliest unused donor of each requested type can be issued first. Dynamic programming over $j,b_j$ maximizes a given linear score. The second solver tentatively takes ones in priority order, keeping each only if the remaining prefixes can still be completed. A feasible alternative using a desired one and an optimum skipping it have differing prefix counts. Exchange that slot with a slot of opposite discrepancy at the next return to equality, or after the previous equality if the difference is negative just before the slot. This moves every affected count towards the feasible alternative by one. Previously fixed bits agree, so the displaced one has no higher priority.

The first sufficient lead is found by searching the sorted release differences. Check the exact maximum a microsecond below each crossing and a feasible value at it. B2 results for binary assignments follow. Gains are rounded.

| Rule | Rows | First lead in µs | Previous upper | Attained | Newly available donor B row → target B row |
|---|---:|---:|---:|---:|---|
| #156 weight | 509 | 5,179,800 | .004445400 | .007380499 | 3319 → 3317 |
| Free weights | 509 | 4,981,550 | .004492286 | .005155149 | 1917 → 1913 |
| #156 weight | 133 | 30,169,221 | .004402200 | .005437474 | 3095 → 3087 |
| Free weights | 133 | 15,983,600 | .004253371 | .005528099 | 3718 → 3714 |

For example, 3319 and 3317 both have flag zero. The extra edge permits a chain changing the six flags from 111000 to 110001. With the optimistic A3 clock the four leads become 3.617445, 2.305424, 27.888166 and 15.057010 seconds. Neither binary family reaches .005 on the 74 cases even with unrestricted time.

For fixed #156 weights, three exchanges or three future donors suffice and are necessary on 509. The corresponding counts on 133 are eleven and ten. These minima are separate from the time minima. For binary words, arbitrary exchanges cost the number of zeros replaced by ones. Future donors cost the range of the prefix imbalance in ones, including the empty prefix. Each type needs at least its maximum prefix deficit. Set aside that many earliest targets of that type, fill the rest from the earliest donors, then use the leftovers. Enumerating bands for the imbalance and allocating costs across blocks gives the exact budgets.

## Continuous adjustments

[The curve solver](curves.py) minimizes clipped quadratic loss for
$\operatorname{clip}(p_i+f(x_i),0,1)$ with one common nondecreasing $f$.
Its primary version fixes $f(0)=0$. Reverse the input for the decreasing
check. Since $15p_i$ is integral, shifts measured in units of $1/15$
have integer clipping breakpoints. Between successive integers each
row contributes a quadratic or a constant. For each possible contiguous
set of knots in such an interval, pool adjacent violations of the ordered
weighted means and constrain the fit to that interval. A saturated term
contributes a constant. The recursion over successive intervals tries every
boundary between the previous prefix and this set. Thus both interiors
and clipping boundaries enter. On ties keep the longest prefix below the
current interval and the smallest shift magnitude on each anchored side.
Use the nearest training knot on that side no farther from zero than the
query, starting at zero. We only use free-intercept fits for hindsight.

For [an upper bound allowing reassignment](levels.py), at each height $t$
the active donors form a suffix of the cue order. The gain derivative for
target $i$ is $2(e_i-t)$ while its prediction is inside the horizon and
zero outside. For every suffix, maximize the weighted sum over targets
available to the active donors, using the two prefix supplies above.
Subtract the full sum for $t<0$. No splitting tied cues is allowed.

Inside a clipping interval each fixed assignment gives an affine sum.
The maximum over assignments is convex, so the chord between the two
one-sided endpoint maxima is an upper bound. For a fixed cut the sum
of successive marginal changes up to that cut telescopes to this chord.
Integrating each marginal up to its own fitted shift yields a separable
piecewise quadratic objective, including the sign change at zero.
The program checks concavity on every piece and uses the interval
recursion above to keep the cuts nested. Different layers may still
use incompatible permutations. A second bound drops nesting and
integrates the upper envelope, including interior intersections.

For a lower bound we use one curve and one actual permutation. SciPy
suggests a matching. We verify every deadline, the block and the bijection,
and recompute the resulting score in exact fractions. We also try the rank
construction of #804. On 509 the best increasing anchored value with
arbitrary reassignment lies in **[.0405196, .0419574]**. The two bounds
do not meet. For the **time** question, at 4,522,290 µs the upper bound
is .004985319. At 4,522,291 µs a feasible assignment saves .005072751.
That proves this first lead without requiring the global optimum. The
analogous optimistic A3 lead is 2,304,467 µs. The code verifies both
sides of the two candidate boundaries found in local exploration.

## Forecasts

Retain the original recorded order at test time. For each held development
date compute all training quantities from the other six, leaving out each
training query's own date when constructing its neighbours and outcome.
The first seven dates then form one frozen reference bank for both later
panels. Inputs from both views of a date stay on the same side of the split.
All dates had already been used. No model or recording was reserved here.

The original flag uses strict x > 0. The one-step search looks at all
observed nonzero absolute thresholds on either side of zero. Add a
positive shift for x at or above a positive cut, or a negative shift
for x at or below a negative cut. Else leave p alone. Optimize over all
heights with the appropriate sign, checking every clipping interval.
Prefer smaller absolute shifts, then larger absolute cutoffs, then the
positive side. Relative scaling divides x by the peer MAD. All used
scales were positive. History uses the lower median of the current
and earlier x values in the block. Rank training sorts inputs against
training residuals inside each block. The fitted weights and all
curves are evaluated on actual queries. Unknown weight cells receive
zero adjustment. The calibration controls fit monotone loss-minimizing
predictions against p, either pooled or separately by flag.

| Rule in [run.py](run.py) | Seven held dates | Six later | Alternate |
|---|---:|---:|---:|
| plain, original #156 | −.000716 | −.004435 | −.002956 |
| weights, fitted as in #932 | −.001657 | −.002442 | −.001366 |
| rank_weights, fit flags and weights | −.008395 | −.009714 | −.007350 |
| offset, constant change | −.010835 | −.000458 | −.001023 |
| flag_offset, one change per flag | −.012162 | −.002249 | −.003230 |
| calibration, p alone | −.018950 | +.002736 | −.003381 |
| group_calibration, p by flag | −.019894 | −.018894 | −.029127 |
| excess, anchored curve on x | −.013140 | +.003112 | +.004517 |
| shift, curve on original risk change | −.015797 | −.003109 | −.002128 |
| rank_excess | −.057083 | −.014163 | −.001115 |
| rank_shift | −.045009 | −.020936 | −.017081 |
| history, curve on median so far | −.009450 | −.001981 | +.000526 |
| history_flag, flag of median so far | −.001709 | −.004605 | −.002337 |
| single, one step on x | −.012537 | +.003156 | **+.005321** |
| relative, curve on relative x | −.007967 | −.005671 | +.000444 |
| single_relative | −.008465 | +.001170 | +.003486 |

These are Brier savings against p. The [primary training plan](plan.md)
used the anchored curve on x. The step and the relative scale were later
checks. No rule reached .005 on 509 held or 133 later cases. When
2 March 2015 is removed from fitting the step, its direction flips.
Holding the later inputs fixed then gives −.014059 on the 133. Rebuilding
their reference bank also changes 16 events and gives −.019769.

## Eight views

Letters give the tag suffix on 091, 100 and 133 respectively. The other
three dates use 097a, 115b and 134a. In each line the outcomes and the
baseline refer to the same cases. We preserve one already chosen step.
The last column gives the saving over p after replacing the query's A3
in the adjustment by the mean of 15 clipped forecasts, one for each
neighbour's A gap. Eligibility still requires the query's A3. All selection decisions are unchanged.

| Tags | Dates | Misses / cases | Step saving | Dates better | Saving without current A3 in adjustment |
|---|---:|---:|---:|---:|---:|
| bbb | 6 | 19/133 | .003156 | 3 | .003541 |
| bba | 5 | 15/107 | .005247 | 3 | .003900 |
| bab | 6 | 10/101 | .004737 | 3 | .004270 |
| baa | 5 | 6/75 | .007144 | 3 | .004774 |
| abb | 6 | 19/132 | .001637 | 3 | .002814 |
| aba | 5 | 15/106 | .003425 | 3 | .003027 |
| aab | 6 | 10/100 | .003218 | 3 | .003543 |
| aaa | 5 | 6/74 | .005321 | 3 | .003902 |

For each choice of the first two letters, switching the third to a
drops 12 May and preserves all five other daily results. If their mean
is $V$, a six-day mean of .005 would require a gain of at least
$6(.005)-5V$ that day. For aaa this is **+.003394**. We observe
**−.007299** on sw133b. The value for sw133a is undefined. No missing
outcome was set to zero. Losing the date was necessary for the crossing
among these eight variants, and insufficient for aba.

Following #932 we compare with the mean loss over nonzero offsets in
each recording and ordered role pair, preserving singletons. For a step
we rotate the trigger and keep the receiving row's baseline. As a
separate check [challenge.py](challenge.py) convolves exact distributions
of independent circular offsets including identity. On 74 cases only four
blocks change the score. Of 1,238,630,400 equally enumerated offset
combinations, 398,131,200 (9/28) tie or beat the unshifted step.
On 133 the proportion is 4,327/40,320. We cannot assume exchangeability.
These fractions describe sensitivity, without a significance claim.

For a downward change of size $\delta$ after clipping the saving on a row
is $\delta[2(p-Y)-\delta]$. At $0<\delta\le p$ the saving is positive
on a non-miss and negative on a miss. All eight changes on 74 were
on non-misses. The 97.2% in the [report](../../theories/failed/risk-availability.md)
is the contribution of dates with no misses to total **saving on 74**.
It is separate from the change in the score between panels.
