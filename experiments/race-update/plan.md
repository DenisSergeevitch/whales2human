# Can a paired waiting-time model issue a second forecast?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Exploratory methods test. [T-3462](https://github.com/DenisSergeevitch/whales2human/pull/3462)
fits two counts using one joint rank law. It **explicitly left a common
timeline open**. Its counts, its 2,048-bin witness and the repaired
results of [#4977](https://github.com/DenisSergeevitch/whales2human/pull/4977)
are known. [#4985](https://github.com/DenisSergeevitch/whales2human/pull/4985)
tests the early count by recording. [T-2720](../../theories/current/reply-witness.md)
checks unconditional simulated answers against a shared timeline.
Here a forecast after **no new marked onset** must agree with the
first forecast conditional on that update. We have not counted
such pairs or scored a refresh.

## What is being assumed

Use the [T-3462 inputs, 13 dates, screens, clocks and rank model](../race-ranks/plan.md)
including @venglov's censoring correction in [T-1806](../after-overlap/score.py).
Apply unchanged to the original S19A table, then both repairs with
accumulated and S01 onsets per [#4592](https://github.com/sergey-nechaev/whales2human/tree/0bda57ab2b13b4d8126a035b09c4a59c16f3be76/experiments/s19a-rows).
Use the two pinned readers and [verification procedure](https://github.com/weals-theater/whales2human/blob/f641be1ac271bb2db383336ad6c8ed3f734fdace/experiments/early-race/plan.md).
All same spent dates, one tag per date, never pool different tables.

W denotes the wearer label, C the first of all other labels or a
newcomer. Model the stream of retained onsets in each tag and REC.
Treat role, validity, copy-screen information and disputed flags as
supplied retrospective metadata. No actual animal has to know these.
Use the **raw** pair of delays including a possible failure to return
by 15 s. Keep the four starter probabilities, and the same conditional
delay distribution among solo and joint starters, as in T-3462.
Resolved windows alone enter count comparisons.

**Additional hypothesis.** On a path with no new retained onset,
the only update is elapsed time. Neither latent clock is replaced.
At each permitted refresh δ after the first decision, the model must
give both raw marginal forecasts obtained by aging the clocks,
conditional on neither side yet returning, up to the **original**
15 s horizon. Reuse the same training fits. Include the newcomer
rate. A voice aging past 30 s contributes zero. If the forecast sees
new contextual information, or the pairing is only an aggregate
device at isolated origins, this consistency requirement need not hold.

## Actual requests

Take every eligible anchor, including unresolved ones, at decision
s = W onset + 1 s. In the same tag and REC try every later W opener
already present by s. Its decision t must satisfy 0 < δ=t−s ≤ 1 s.
Check its eligibility and cue class on the prefix through s with
no further starts, using listed clicks through t for the copy test.
Primary observed pairs require no valid onset in (s,t] and at least
one later valid onset after t. Require a real second eligible anchor
with identical inputs on that path. Tabulate by date, including
candidates with intervening starts, right truncation and lost support.
The last listed onset is a support proxy only.

Recompute the second marginal curves directly from its own active
voices, ages and prior gaps. Compare to aging the first clocks at
all hazard edges of either representation through the common horizon.
Require agreement to 10⁻⁹, including under independent pairing.
Report separately pairs with both winners labelled, pairs with a last
listed onset at or beyond t+15 and pairs with no additional listed
clicks in (s,t]. For a further control report the naive aging error
when there is an intervening valid onset and both real anchors exist.
Do not count those cases against the model.

For raw CDFs F,G at s, w=F(15), c=G(15), and joint conditional
rank CDF K, the first forecast gives

    J(x,y) = 1−F(x)−G(y)+wc K(F(x)/w,G(y)/c).

Compare J(x,δ)/J(δ,δ) to (1−F(x))/(1−F(δ)) and the analogous
C survival for δ≤x≤15. Use the [published witness](../race-ranks/pairing.json)
on the original table, then transport it unchanged to repairs as a
sensitivity. Check both endpoints and every intervening rank-bin edge
of the varying coordinate, where a piecewise linear maximum must occur.
Predict a maximum absolute mismatch >0.001 on at least one original
observed pair. Require both readers, an independent reconstruction
and a passing independent-pairing control. No pair, unsupported clocks,
zero conditioning mass or disagreement leaves that comparison open.
Report all pair maxima, including failures of this prediction.

## Could other laws do better?

At a refresh, survival of W to the original horizon while C survives
to δ has probability (1−w)(1−G(δ)). Hence the extra hypothesis
requires J(δ,δ)=(1−F(δ))(1−G(δ)). It also requires K(u,b)=ub
for every u≥a, and K(a,v)=av for v≥b, where a=F(δ)/w and
b=G(δ)/c. For a common law apply all such actual constraints to
every scored window in its own table. Bound the C wins by disjoint
vertical strips. For each observed constraint and rate edge x through
15 with G(x)/c≥b, the rectangle U>max(a,F(x)/w), V≤b must win
and has its product area. Integrate the tallest guaranteed rectangle
at each U. Add the C-only mass and condition on any return. If this
bound does not exclude a target, leave other common laws open.

Separately test a rule that refreshes every second, matching the
decision delay, and every quarter second, matching the training bins.
These are additional requests even where no second anchor exists.
For each consecutive interval (a,b] of this grid from 0 to 15 s,
C wins whenever its return lies in (a,b] and W comes after b.
Sum the forced masses (1−F(b))(G(b)−G(a)) and divide by w+c−wc.
Even different laws per window must obey this bound. Predict the
one-second bound excludes the joined count on the original and both
repairs. Compare both arms, by date and without 2 March 2015
with clocks retrained. A forced excess must exceed 10⁻⁶ in the arm
fraction in both readers with conservative rounding. Keep any weaker
result separate. Check synthetic independent and correlated examples.
These tests concern conditional forecasts of annotations. They cannot
establish an actual omission or a response, reject a realized count
statistically or overturn T-3462's aggregate calculation.
