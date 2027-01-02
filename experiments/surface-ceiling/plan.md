# Does the water surface fit the mirror construction?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

## The competing explanations

One source plus a reflector can show two lag paths.
[#3350](https://github.com/DenisSergeevitch/whales2human/pull/3350)
constructed an example with an unconstrained reflecting plane,
two moving receivers and 382 selected arrival pairs. A free
reflector need not be the sea surface. On the **same** two sw090
conversations we now ask whether the independently measured
pressure on the two receivers allows a horizontal surface in a
larger family of that example. If receiver depths are much too
small to accommodate both rays, a formally exact timing fit can
fail as a physical surface explanation.

[#1890](../../theories/failed/mirror-window.md) screened two
candidate copies within a series on one tag.
[#2905](../../theories/current/surface-delay-budget.md) applied
the twice-depth bound to four buoys in Norway.
[#640](../../theories/current/vertical-path.md) tested opposite
wearer credits with vertical separation.
[#3349](https://github.com/DenisSergeevitch/whales2human/pull/3349)
optimized the number of freely paired marks. Here we use a **direct
arrival from one emission and a reflected arrival from another**.
No observation of both copies is required. Positions of both receiver
and source can change. Either order of emission is allowed.

Both conversations are from 31 March 2015 off Dominica. One spent
day, overlaps S01. We know all #3335 timing conflicts, the fitted
#3350 mirror excess 171.779675 ms, the 50 ms spacing failure,
prior depth-difference work and the data faults. These are previously
used deployments. This new cross-ray screen and the joined pressure
values for it have not been scored. We condition on matched annotations
after both conversations, with no prediction, behavior, caller,
recipient, hearing, silence or progress claim. No new animals or
independent replication. This audit tests an explanation of reception.

## Mark and pressure selection

* Reuse the [#3350 input mask](https://github.com/weals-theater/whales2human/blob/0f1f2426e0425dfde6a5c85db05536c0c4431736/experiments/image-source/plan.md).
  [S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93
  and @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  at 986269cf39559b823b2d07670f07982158bcd7b7. Header line one.
  Keep links unique at each endpoint within S19A sw090a/b.
  Require (Tag, REC, Bout) on A and B as for 2092/2377 in the
  first or 2173/2460 in the second. Start at TsTo seconds and add
  successive positive finite ICI1, ICI2, ... through nClicks or
  stop before first failed gap. Pair elapsed times from each
  row's own start within 1 ms inclusive, unique both ways.
  Drop a pair if either member is within 1 ms inclusive of
  another row on its tag across the deployment. Keep every
  remaining pair, no pulse, credit or overlap filter. Stop on
  count mismatch (34 series / 156 and 42 / 226).
* [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al.
  version 2, sw15_090aprh10.mat and sw15_090bprh10.mat. Check
  [file hashes](../pair-range.sha256), 10 Hz fs, finite 1-D p
  after squeezing. No angles. The 090b initial fault and both
  release exclusions in [tools/s06.py](../../tools/s06.md) are
  outside the target. Require all samples used after 3 s and
  before 36851 s for A and 32423 s for B, the earlier listed
  B cutoff. Abstain on any missing coverage in a conversation.
* Use each mark's own clock in seconds, with the zero lag join
  motivated by [#488](../../theories/current/coda-clock.md) and
  floor convention of #640. Mark time t has a possible pressure
  join shift ±w seconds including any time-label error at the
  join. The sample at index k is at k/10 seconds, starting at
  zero. Take every integer k from floor(10(t−w)) through
  floor(10(t+w)), inclusive on both ends. Use the largest p
  there rounded **up** to .001 m, with minimum zero, add the
  per-read error e and 0.101 times the receiver speed cap V in
  m/s to allow movement to the mark from its preceding sample.
  This is Z, an upper bound conditional on pressure calibration,
  the join allowance and at most .101 s per pressure interval.
  Mark movement at the join is included in w. Permit different
  shifts for every mark. Do not infer dilution of the delay
  difference from this join window.

## Necessary geometric constraint

Use one constant propagation speed C, a flat fixed surface, straight
direct rays, single reflections and source and receivers below it.
No range, depth of source, acceleration, heading or constant clock
offset needs to be known. Each selected pair comes from one emission
and takes the same type of ray on both tags. As in #3350 the true
mean travel times for direct and reflected marks are J and J+H.
Free J, H in [60,300] ms. Permit any spacing of emissions, including
coincidences. Unlike #3350 require no common trajectory between the
two conversations in the main comparison. Test them separately.

Use milliseconds. For an alleged direct mark d and reflected mark
e let T_A and T_B be the signed arrival increments e minus d on
each recorder, m=(T_A+T_B)/2 and y=T_B−T_A. Let
E=2µ+γ max(|T_A|,|T_B|) for independent per-mark movement µ and
fractional clock allowance γ on these increments. Thus each true
increment differs by at most E, as do m and y/2. Constant clock
offsets cancel. Require the following at both receivers, σ = −1
on A and +1 on B, with C and the speed bounds U for the emitter
and V for each recorder in m/s.

    max(0, C(H+σy/2−E) − U(|m−H|+E))²
      ≤ V²(|T_σ|+E)² + 4·1000² Z_σd Z_σe .

Indeed, in true time the difference of travel times is H+σy/2
and the emission separation is |m−H|. The difference of the two
travel distances cannot exceed source displacement plus distance
from one receiver position to the reflection of the other. The
latter squared is actual displacement squared plus four times the
product of depths. Use a one-sided bound for the travel difference.
This relaxes the problem and is monotone in H for U<C. Therefore
failure at 60 ms excludes every H in the original range.

For the same ray require |y| ≤ r |m| + 2E, with r=.006 as
in [#3335](https://github.com/DenisSergeevitch/whales2human/pull/3335).
This follows because the changes in m and y/2 have absolute values
summing to at most E. Also test the physical constraint on both tags

    max(0, C(|y|/2−E) − U(|m|+E)) ≤ V(|T_σ|+E).

Both reflected positions can be mirrored without changing their
separation. The r term is a separate model assumption. Repeat
without it to expose any dependence on the earlier lag rate.

## Test and stopping rules

Primary settings C=1500, U=V=10 m/s, w=1 s, e=1 m, µ=.5 ms,
γ=.0001. These stress allowances are chosen for the calculation.
They are not measured speeds or uncertainty estimates. V exceeds
the speed bound in the #3350 example. Use one binary label per
linked series. For **every** unordered pair of retained clicks,
including within a series, forbid either same label if a same-ray
test fails. Forbid a different-label assignment if its oriented
inequality fails on either tag. Each ban is a two-literal clause.
Report satisfiability using implications or a complete equivalent
check. A fit is only passage of necessary inequalities. A failure
is conclusive for this particular model and selection only.

Count a pressure exclusion only if same-ray rules alone allow
labels, adding pressure at 60 ms rules out all labels, and the
failure survives a separate label per retained click pair. No
pooling. Controls with no depth cap and a constant artificial
300 m instead of Z. Find the largest allowed H on a .001 ms grid
[0,300] or report failure or censoring. Under primary settings
also find the smallest uniform extra depth padding in .001 m
steps [0,300] admitting 60 ms and 171.779675 ms. These are
bounds for this test alone.

At 60 ms list each pair of series with a pair of clicks failing
both orientations and both same-label assignments. Count such
edges. Find the maximum number of vertex-disjoint edges in the
click and series graphs as lower bounds on repair. For each such
series pair show a witness minimizing the larger of the two
oriented ceilings on the .001 ms grid, ties by lower retained
ordinals in increasing A-line order. Show increments, depths and
all four verdicts. Repeat the primary feasibility test after each
single series deletion and each single click-pair deletion,
without rematching.

Vary U=0, V=20, w=.1 or 11.27, e=5, µ=0 or 1, γ=0 or
.0002, C=1450 or 1550 one at a time. Combine U=V=20, w=11.27,
e=5, µ=1, γ=.0002 and C=1450. Remove the r term separately
at primary and combined settings. For each report feasibility
at 60 ms for both label resolutions and the series H ceiling.
Check extraction, arithmetic, synthetic known geometry and small
systems by exhaustive assignment independently.

Variable mean travel, asymmetric rays, other reflectors and
multiple sources remain possible. No interpretation as the
number of participants.
