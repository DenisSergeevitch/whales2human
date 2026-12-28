# Can three codas identify a timing contrast that no pair can?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory
measurement study and calibration on reused records

## Why three?

[#3381](https://github.com/DenisSergeevitch/whales2human/pull/3381)
showed that only one of 14,593 coda pairs admits a linear comparison
with the prescribed width, onset and pace controls. A pair must use
opposite weights to cancel an arbitrary shared time profile. Three
weights can sum to zero without any two being opposites. We predict
there is **a triple on the same records with a certified positive
margin although all three of its pairs are provably impossible**.
One certified example settles this existence question. A second,
harder question is whether there is enough information for a
retrospective movement test. Keep those verdicts separate.

This differs from [#3372](https://github.com/DenisSergeevitch/whales2human/pull/3372)
(swapping durations at fixed width), [T-429](../../theories/current/stillness.md)
(turning near the first click), and [#551](https://github.com/DenisSergeevitch/whales2human/pull/551)
(within exchanges). [T-2818](../../theories/current/which-no.md)
and the [movement guide](../../theories/current/listener-summary.md)
motivate the power check. Prior pair counts, signs and calibration
including the clipping counterexample were seen. No triple inventory,
triple filters or triple scores before this plan. No independent
encounters or progress claim.

**A mathematical possibility.** Consider three sets of possible
templates {e1,e2}, {e2,e3}, {e1,e3} on three orthogonal coordinates.
Every pair shares a template. Use the three rows (1,1,−2),
(−2,1,1), (1,−2,1), divided by four. Each has unit absolute sum,
all rows sum to zero and every own-template gain is 1/4.
Test this example and a control sharing one template across all
three. These abstract vectors cannot settle the interval question.

## Freeze the population

Use the [#3381 plan](https://github.com/weals-theater/whales2human/blob/3cb6ca137854eaa44dd294e0bfc4db685280eea9/experiments/width-guard/plan.md)
and its [reader](https://github.com/weals-theater/whales2human/blob/3cb6ca137854eaa44dd294e0bfc4db685280eea9/experiments/width-guard/cohort.py)
as part of this protocol. Check all [23 inputs](../heard-call.sha256).
The Dominica Sperm Whale Project recorded the encounters. Use
Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
at aab40e2 and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
Use the original T-429 readers including uncorrected orientation
for membership. Require agreement on all 599 targets and 3,010
matched moments and the original selection digest. Exclude three
invalid gap lists and 45 unpaired calls. Stop on disagreement.
All 14 dates and any same-date S01 copies are spent. Keep the seven
groups joining dates transitively through modal wearer names across
22 tags. No fitting or train/test split.

Build every unordered triple in the 551 partnered non-wearer calls
with identical S19A Tag and nClicks, and all three start separations
at least 10 s. Order positions by decimal TsTo then S19A line with
header one. The 14,593 allowed pairs must reproduce. Independently
recheck the [interval identities](https://github.com/weals-theater/whales2human/blob/3cb6ca137854eaa44dd294e0bfc4db685280eea9/experiments/width-guard/identity.py).
Require an exact obstruction on every constituent pair. Exclude any
triple containing the sole surviving pair, lines 444 and 644.
Report counts at every step and by date, including empty dates.

This is a retrospective test using complete calls, future labels
and a selected pool of comparisons. We only know a coda is marked
as coming from another source on the potential listener's tag.
Misassignment, repeated marks, sensor faults and anticipation can
imitate an effect. Missing annotations cannot establish silence.

## Filter and a boundary for identification

For each event i take d as the exact sum of n−1 printed gaps and
p = min(3,(n−1) ICI1). Relative to the first click take
k = 1.5,1.6,…,7.5 seconds. Write H(a,b) for the 61 lengths of
overlap of [a,b] with [k−.5,k+.5]. The response family has widths
1 to 3 and centers d+2.85 to d+3.15. Form the vertex list V_i at
all intersections of endpoint lines a or b = k±.5 and the four
boundaries of that closed polygon, keeping those inside, unique in
decimal coordinates, in ascending (a,b). Linear gains attain minima
at vertices since each cell is affine.

For every triple seek three rows w_i. Require

* sum over i of w_i = 0 at every k, canceling any shared profile,
* each row has absolute sum at most one,
* each w_i cancels its own nuisance matrix N_i with columns in order
  1, k, H(3−q/2,3+q/2) at q=1,1.2,…,3, then H(p_i+2,p_i+4).
  The eleven fixed-center shapes span all onset widths in [1,3],
* every w_i · v ≥ g for its own vertices. Maximize g.

**Obstruction.** Positive gain is impossible precisely when there
are nonnegative vertex weights λ with total one over all arms, a
shared vector z and arbitrary coefficients u_i such that

    sum over v in V_i of λ_iv v = z + N_i u_i   for each i.

Some arms may have zero total weight. Dot with the corresponding
rows and sum to prove impossibility. Conversely project the finite
list of single-arm templates in the 183-dimensional space onto
the subspace satisfying all equalities. Unless their convex hull
contains zero, its nearest point to zero strictly separates all
templates. Rescale the rows together to obey the norm bounds.
A zero in the hull gives exactly the displayed obstruction.
This permits collective cancellation even where different pairs
fail for different reasons.

Before solving, remove the following exact impossibilities in order.

1. An arm has d within .15 inclusive of zero or its **own** pace.
   Also exclude if its pace is at most 1 and d lies within .15 of
   half that pace. Exchanging right endpoints of the two-second
   onset and pace pulses makes two permitted pulses for this arm.
2. A common two-second pulse is either allowed or protected on
   each arm and allowed on at least one. Test centers, after
   subtracting 3, at zero, all p values and all d±.15.
3. Extend the [#3381 nested intervals](https://github.com/weals-theater/whales2human/blob/3cb6ca137854eaa44dd294e0bfc4db685280eea9/experiments/width-guard/obstruction.md).
   Relative to 3 s, seek the same interval [t,t+2L] on all arms.
   Assign each arm a type 0, 1 or 2 in all 27 ways. For type 0 its
   center t+L must be allowed. For type m > 0 the center L/m must
   be allowed and t+(2−1/m)L ≤ 1.5. Try L = max(.5, m(d_i−.15)
   over positive types), t = max(.5, d_i−.15−L over type 0).
   Check L ≤ 1.5 and every inequality including upper center limits.
   Verify each positive type by adding m intervals centered at L/m
   with radii t+(2j+1)L/m, j=0,…,m−1. Subtract onset pulses of
   radii t+2jL/m. The remainder is the shared interval. All three
   rows would have to score it positively. Check in integer units
   of 10⁻¹⁶ s or rationals, including all endpoints exactly.

If over 2,048 candidates remain, sort within each date by ascending
SHA-256 of the ASCII comma-separated three line numbers in position
order, no spaces or newline, then that tuple. Take one per date in
ascending year and day-of-year order, cycling nonempty lists until
2,048. Otherwise solve all. Give the untested count. No universal
negative when any candidates are untested or numerically unresolved.

## Computation and independent checks

Use CPython 3.12, NumPy 2.3.5, SciPy 1.17.0 linprog highs-ds, one
thread, presolve on, primal and dual tolerances 1e−9, other defaults.
Variables in order are the nonnegative positive halves of all three
rows in event then k order, the negative halves likewise, then
nonnegative g. Minimize −g. Equalities first the 61 sums then each
arm's nuisance columns. Use inequalities g minus gain ≤ 0 in event
then vertex order followed by three norm budgets on the split rows.
Retain solver tie choices. Recheck all vertices and constraints,
and bound g above using the nonnegative inequality multipliers on
vertices normalized to sum one. After subtracting the corresponding
rescaled equality contribution, sum the three maximum absolute row
residuals. More generally, on the split variables sum over arms the
larger of zero and the largest residual among free coordinates of
each arm. Use this version when the signs are asymmetric or some
variables are fixed. Any equality combination gives a valid bound.
Require objective gap, norm excess, worst gain discrepancy and
absolute equality errors ≤1e−7. Record failures, never count them
as excluded. A row set qualifies if its minimum recomputed gain
minus 1e−8, called m, reaches .0001. Report exact obstructions,
verified upper bounds below threshold, retained and unresolved
separately. A small upper bound alone cannot certify exact zero.

On the qualifying triple with greatest m (ties by ordered line
tuple) independently verify an **exact** witness. Row-reduce the
homogeneous equalities over rationals, round free coordinates to
12, 18 then 24 decimal places, back-substitute and jointly rescale
to the unit budgets as necessary. Check all gains exactly. A strict
rational gain above zero establishes existence even if reconstruction
loses the .0001 practical floor. Report failure if unverified.
Also independently enumerate intersections via generic two-line
systems and check centered overlaps by distance. Draw 100 random
widths and offsets per arm per retained triple from default_rng(3381),
in solved order, width then offset vectors, and check the floors
and cancellation under a common profile and independent declared
nuisance terms. Use a separate default_rng(3382) for standard normal
profiles and coefficients. Report discrepancies above 1e−7.

## Clipping and rivals

On qualifying triples compute these diagnostics separately, using
the same program and gates. No alternative replaces the primary.

* Cancel all three pace columns in position order on every row in
  place of just its own, to test reliance on different rival spaces.
* Protect against partial clipping. Replace w+−w− in **gain rows
  only** by .5 w+−w−. This bounds the worst gain when each affected
  sample independently retains 50 to 100% of the planted dip.
  The bound is sharp using disjoint positive and negative halves.
* Demand nonnegative gain for every clipping pattern, while keeping
  the original strictly positive **unclipped** margin. Constrain w_i
  to be nonnegative at all k where some permitted response overlaps
  its window. This is necessary by retaining just one coordinate
  and sufficient by summation. Impose this by fixing the negative
  half there to zero. Compute the upper bound over the free split
  variables of each row. Strict gain under arbitrary clipping is
  impossible because an already zero trace cannot fall.
  A duration range ≤1.30 s already rules out this third diagnostic.
  The possible support on arm i has radius 2.15 around d_i+3. A
  one-second pulse on the shortest call shifted +.15 has support
  inside all three ranges. The row sum forces every weight there to
  zero. Also impossible if any |d_i−p_i| ≤.65, since the pace support
  then lies inside the possible support, forcing zero weights on it,
  and a permitted one-second pulse fits inside that pace support.
  Check open support boundaries exactly.

The latter protections concern clipping of a true dip. They do not
ensure cancellation of clipped nuisance profiles. In addition to the
abstract control, reproduce the [positive pair and clipping reversal](https://github.com/weals-theater/whales2human/blob/3cb6ca137854eaa44dd294e0bfc4db685280eea9/experiments/width-guard/clipping.py)
from #3381 as a baseline even if no triple qualifies.

## Distinct traces and a power calculation

Use only primary triples with all starts over 18 s apart. Sort by
decreasing floor(10⁸ m), then the tuple of line numbers. Greedily
keep a triple when each member remains over 18 s from every earlier
kept member on the same tag. This prevents trace reuse on one tag.
Report lost triples, dates, distinct calls and groups. No assumption
of independence between different tags or within a linked group.

Use [the exact #3381 clock and movement measure](https://github.com/weals-theater/whales2human/blob/3cb6ca137854eaa44dd294e0bfc4db685280eea9/experiments/width-guard/plan.md).
Take floor(10 TsTo) on each local tag, interpolate raw components
to 10 Hz on sw134a. Y+ and Y− at ±k are log(1 + degrees between
magnetic vectors half a second either side), using atan2 of cross
product norm and dot product. Set Y = Y+ − Y−. For each retained
triple on date h with n_h triples, add

    −m sum_i w_i · Y_i / n_h   to the numerator
     3m² / n_h                 to the denominator.

Divide totals. Give separate post and pre, contributions and deletion
by date, group sign tail, acceleration in place of magnetic vectors,
all 21 common sensor shifts from −1 to +1 s in tenths and the range
summing per-tag extrema. Also give the count sharing REC and Bout.

Cyclically reassign the three paired traces within each triple.
Use the same cyclic shift for all triples of a linked group,
independently across groups. For that group's three numerator values
s0, s1, s2, the row sum makes their mean zero. Their population
variance is at least s0²/2 since s1+s2=−s0. It is strictly positive
for a nonzero unshifted contribution. Verify the identity, bound
and actual spread. Enumerate all 3^G shifts including identity.
Report the upper tail and ties within 1e−13 on the raw numerator.
With different doses on different arms, identity need not maximize
this score. Use this as an assignment diagnostic only. For each group define
spread as the largest minus smallest of its three values.

The timing prediction requires ≥100 disjoint calls, ≥5 linked groups
with cyclic spread above 1e−13, information after each date deletion,
positive primary and post coefficients, positive primary after
each date deletion and one-sided linked-group **sign** tail ≤.05.
Enumerate all 2^G assignments of group signs, including identity,
counting totals at least observed minus 1e−13. This symmetry
reference is distinct from exchangeability under cyclic shifts.
Neither is a random assignment to animals.

### What could this study detect?

In a noiseless model with no pre difference, canceled nuisances,
no clipping and independent unit-probability or half-probability
responses of amplitude .3 on each call, every active group has a
positive contribution. Each active event adds at least .3 m²/n_h,
above 1e−13 even at the floor since there are at most 183 triples.
The cyclic variance is positive, deleting one date cannot erase
five active groups, and the sign tail equals 2 to the negative number
of active groups. Given the structural gates, ideal detection thus
equals the probability of at least five active groups. For a group
with r triples and event probability q, inactivity is (1−q)^(3r).
Enumerate the independent group subsets for q=1 and .5. This is a
theoretical benchmark. It is not power on animal recordings.

With any disjoint primary support, use 1,024 conditional calibrations
from default_rng(3383). Per replicate draw independent integers 0–2
inclusive for cyclic shifts in sorted group order, positive np.roll.
Then draw three independent uniform [0,1) vectors in selected triple
and position order for selection, width 1+2u and offset .30u−.15.
Share draws. Keep the selected filters and compare the full rule
above after subtracting pulses from reassigned post and clipping at
zero. Report passing and positive counts, failures over all draws and
95% Wilson intervals for conditional simulation error.

* No change. Randomized shapes at .1, .3 and .7 in all calls or
  those with first draw below .5. Reference .3 on half. Also .3 in
  all calls with nominal center and two-second width, and separately
  with three-second width. Repeat reference without clipping.
* False endings with rising amplitude log(2) times min(1,d/1.5)
  and its complement in log(2). Use random widths centered at 3 s
  and 3.35 s after the first click, then two-second pulses centered
  at 3+p and at 3+min(3,(n−1) times the mean of the first n−2 gaps).
  Reverse the .3 two-second true injection on all pre traces only,
  with clipping.
* Repeat unchanged and reference after dropping the date with the
  largest denominator contribution, tie earliest, reusing the same
  assignments elsewhere. Report empty support.

No disjoint support means no movement score or rotations. Insufficient
support forces calibration and description only. Below 80% recovery
at reference or above 10% full passes in any false or unchanged
condition, or a primary sign reversal on the tag shift grid, withhold
any endpoint-specific interpretation. Low detection cannot rule out
a movement response. Even a successful comparison cannot identify
the listener, establish hearing or distinguish an anticipated ending.
