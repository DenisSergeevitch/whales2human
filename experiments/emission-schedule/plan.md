# Can one emission schedule survive losing the decisive series?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#3361](https://github.com/DenisSergeevitch/whales2human/pull/3361)
allows a moving source, moving tags, both rays, unmarked arrivals
and copies. It keeps a single ray choice for each mark but allows
a different time difference for every comparison. Its second
exchange fails the [#3350](https://github.com/DenisSergeevitch/whales2human/pull/3350)
spacing reference of **17.173325 ms** on just one comparison,
between A lines 2168 and 2169. Its ceiling is 14.615 ms on a
.001 ms grid. Could dropping one of those links rescue the spacing
once *every* comparison has to fit one timeline, including the
delay of each path even when it goes unmarked?

## Decision

* Primary prediction. In the second exchange the reference spacing
  still fails after **any one whole linked series** is removed.
  One complete schedule at the reference after one deletion defeats
  this prediction. Test each of 42 omissions separately, leaving
  all other links fixed. Report rescuing series, exclusions and
  unresolved cases. Dropping the series removes both its views.
* Give certified brackets for the largest passing floor g on
  .001 ms steps from 0 through 50 ms for all 226 pairs and for the
  most favorable omission. Report censoring. Compare to #3361's
  ceiling on the same full input. Do the common timing constraints
  lower it? A proof of the same ceiling needs a full schedule too.
* At the reference repeat the second-exchange omission test
  (i) without the latent delay constraints below, keeping the common
  emission times, and (ii) with no copies, keeping latent delays.
  Reuse certificates by containment. As positive controls require
  full-input passage in the first exchange at 25 ms and the second
  at 10 ms under the main model. [#3379](https://github.com/DenisSergeevitch/whales2human/pull/3379)
  exhibits smooth stationary-source fits with shortest gaps over
  these values. A failed positive control voids the field comparison
  until explained. No time floor here has biological calibration.

We have seen these inputs and the prior results. No new scores for
this test. [#3366](https://github.com/DenisSergeevitch/whales2human/pull/3366)
counts deletions on individual tags. [#3437](https://github.com/DenisSergeevitch/whales2human/pull/3437)
rematches direct paths. Here the links stand apart from the specified
omission. [#3435](https://github.com/DenisSergeevitch/whales2human/pull/3435)
imposes close receivers and a time map from other clicks. Here the
clock offsets, positions and acceleration are free. One used date,
31 March 2015 off Dominica, sw090a/b, overlapping S01. No holdout,
independent encounter, forecast, caller, listener or behavior claim.
Wrong links, extra reflectors, movement outside the budgets, short
gaps or clock errors can defeat the comparison.

## Fixed selection

Use the [#3361 plan](https://github.com/weals-theater/whales2human/blob/52ed820eef370cc3e4ed9c0a96b40c419d169783/experiments/free-echo/plan.md).
Read the [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV at
aab40e2 from DSWP and Assayag et al., @lemonleks' links at 986269c
from [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074),
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture)
pressure on sw15_090a/b. Link only for the first two, CC BY 4.0
for S06. Verify SHA-256 before use.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  s19a.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  pairs.csv
3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371  sw15_090aprh10.mat
277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8  sw15_090bprh10.mat
```

Header line one. Use S19A sw090a/b links unique at both endpoints
within this tag pair. Select the (Tag, REC, Bout) keys on A and B
at 2092/2377 or 2173/2460. Starting at TsTo seconds add successive
positive finite ICI fields to nClicks or first bad gap. Match times
elapsed from the two row starts within 1 ms inclusive, unique both
ways. Reject a pair if either mark lies within 1 ms inclusive of
another row on its tag, deployment-wide. No other filtering. Require
34 series with 156 pairs and 42 with 226. Index by A line then
original click ordinal from zero. Remove any test series **after**
this selection.

For a mark at t seconds take the highest S06 p in metres over all
indices floor(10(t−1)) through floor(10(t+1)), inclusive. Check 10 Hz,
sample zero at time zero, finite coverage and times strictly after
3 s and before 36851 s for A, 32423 s for B. Round the maximum up
to .001 m, floor at zero and add 1 m and .101 V m. This depth cap Z
allows a separate ±1 s pressure join error per mark, 1 m read
error and movement from the preceding knot. Stop on failed checks.

## Model and difference constraints

Use ms, mm and m/s. Sound speed C=1500. Maximum speeds U=10 for
the source and V=10 for each receiver. At every emission allow a
direct ray D and one planar surface return R at each tag. Each
paired mark represents one emission observed on both tags, with
one ray per tag, any of DD, DR, RD, RR. A second paired mark may
represent the same emission only by using the **other ray on both
tags**. No individual arrival is selected twice. Unmarked rays
are unrestricted. Assume speed limits through both possible arrivals
even if one is missing. No ordering of emissions by observed time.
Allow any clock origin per tag, time-label error µ=.5 ms per mark
and clock error change at most γ=.0001 times the elapsed nominal
time on that tag.

**One timeline.** Use a variable x_i equal to minus the time of
emission i. For every i,j choose either emission order or a tie.
In forward order P=x_i−x_j must be ≥g, in reverse swap the indices.
For a tie require P=0 and complementary rays. For g=0 allow weak
ordering without a tie label as a relaxation. For every branch
require the following [#3361 bounds](https://github.com/weals-theater/whales2human/blob/52ed820eef370cc3e4ed9c0a96b40c419d169783/experiments/free-echo/plan.md#pair-bounds)
on **that same P** on both tags, using the forward formulas also
for a tie. With signed observed increment T on a tag, put

    E = 2µ + γ max(|T_A|, |T_B|)
    D(t) = V|t|, R(t) = √((Vt)² + 4 Z_i Z_j)
    (C(T−E)−L(T−E))/(C+U) ≤ P ≤ (C(T+E)+Q(T+E))/(C−U).

L and Q equal D except L=R when this tag switches D to R, Q=R
when it switches R to D. These bounds follow from the triangle
inequality after mirroring one receiver when paths differ. The
fixed-position reflection cannot shorten the path.

**Keep both delays.** At each paired mark and tag use two more
variables d_i,r_i. They are the direct and reflected travel times
minus the clock offset and clock error at the observed mark. Write
t_i for the local timestamp in ms and y_i for the selected d_i or
r_i. Require

    t_i−µ ≤ y_i−x_i ≤ t_i+µ
    0 ≤ r_i−d_i ≤ 2 Z_i/(C−V).

At the observed receiver position the path excess is at most twice
the depth. Moving the receiver until the other arrival changes this
at most V times the gap. For each pair of marks define

    H = min over tags of (C(|T|+E)+R(|T|+E))/(C−U).

This is an upper bound on |P| in either order by the same triangle
inequality. For each tag, on each path y=D or R, require

    |y_j−y_i| ≤ ((U+V)/(C−V)) H + γ |T|.

For ties use H=0 here. Indeed a change h in travel time along a
fixed path satisfies C|h| ≤ U|P|+V(|P|+|h|). This applies to the
same ray even if only the other ray was selected. These are necessary
constraints. A schedule can pass without realizable 3D geometry.
Omitting latent delays drops d,r and their constraints only.

## Certification and controls

Use exact decimal terms and rational arithmetic. Round each
radical up to the nearest 10⁻⁹ mm before using it. Round all final
lower difference bounds down and upper bounds up to 10⁻⁶ ms.
At fixed labels, order and ties the result is a system of integer
difference constraints. Flooring each potential in any real solution
of these rounded constraints preserves every inequality. A solution
can be checked in integers. A negative cycle precludes one.

Use numerical optimization for proposals only. Accept passage only
with feasible potentials for all retained events and both tags,
and exclusion only with exhaustive discrete branches on a sufficient
subset, checked by negative cycles or equivalent exact certificates.
A conflicting subset excludes any superset. If bounds cannot be
closed, give the best certified bracket and report unresolved.
No extrapolation from failed optimization. Distribute labels and
order or obstruction indices with a deterministic replay, no source
timestamps.

Before field scoring check a stationary synthetic emitter with
two observations per emission, the loss of that solution when
copies are disallowed, exact ties at a spacing boundary, and a
case where every comparison passes but one timeline is impossible.
Use independent reading and a second calculation of the decisive
constraints. Report all omissions that can alter the primary
conclusion and all failed controls. No discovery or progress claim.
