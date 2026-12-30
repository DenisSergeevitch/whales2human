# Which warnings are possible?

[Result](../../theories/failed/quiet-before-ascent.md) · [Replay](README.md) · [Record of earlier choices](protocol.md)

## Pressure starts and clocks

Add the following seconds to each local timestamp to obtain nominal common time. Use both directions. For event coverage and cost use only the first two tags on the seven included dates. A tag then supplies the marks for exactly one B stream. The wider forecast uses all directions, including six on 19 March.

| Date | Tag suffixes after sw | Seconds added in order | Block | Event panel |
|---|---|---|---:|---|
| 2014-04-16 | 14_106a,b | 0, 12898 | 1 | yes |
| 2014-04-24 | 14_114a,b | 0, 4286 | 2 | yes |
| 2014-04-29 | 14_119a,b | 0, 1870.17 | 3 | yes |
| 2015-03-02 | 15_061b,c | 0, 3833.84 | 4 | yes |
| 2015-03-19 | 15_078a,b,c | 0, 1224.22, 2466.84 | 5 | a,b |
| 2015-03-31 | 15_090a,b | 0, 1449.72 | 6 | yes |
| 2015-04-01 | 15_091a,b | 0, 2011.47 | 6 | no |
| 2015-04-10 | 15_100a,b | 0, 2751 | 7 | yes |

Use [T-3357's clock and wear conventions](../gaps-before-climb/plan.md) with the explicit endpoint choices in the [first plan](protocol.md#first-score). Sort unique S429C times rounded to microseconds, ties to even. Ignore reported click depth. Use 10 Hz S06 pressure only. z(t) is the median of all ten samples in [t−1,t) at integer second t. Require a complete bin. Trim [wear](../behaviour-labels/deployments.csv) inward by 30 s, exclude the [faults](../pressure-faults/faults.csv) with 1 s extra either side, advance 091a pressure from zero-based sample 64320 by 11.23 s and stop 078c at 16346. Discard both 091 tags and 078c for the seven-pair test. These choices bound some known timing problems. Neither accurate drift nor the acoustic travel time is measured.

For each tag at a proposed anchor, require the last 300 pressure seconds at least 100 m deep, ending at depth ≥200 m. B fails the motion screen if it gained >5 m in the last 60 or 120 s or gained ≥3 m in both of the last two disjoint ten-second spans. Pressure comparisons use each clock's last complete second. The retrospective scoring mask requires A wear from at least 60 s before through 480 s after the anchor, with the upper wear end excluded, and valid B pressure through 680 s later.

A local start y requires z(i) − z(i+10) ≥ 5 m for i=y,…,y+50 and failure of the test at y−1. For a terminal start take the longest qualifying suffix through the first depth <100 m after a continuous spell ≥100 m. Require at least 60 s and observed shallower boundaries on both sides. [The earlier two-case audit](../between-climbs/README.md) motivates this endpoint. For the alternate definition use a 20 s difference of ≥10 m, stepping by one second.

Retain a start if **some whole B second** 23 through 610 s earlier passes the paired anchor checks. Transfer that second to A before flooring. No mark on A is required. The endpoints come from 3 + 10 + 10 and 480 + 10 + 120. Fix the resulting lists before asking if any gap could fit. This conditions the result on enough history and follow-up. We also count all complete terminal starts and credit incomplete A coverage to the hypothesis.

## One warning per qualifying pause

The last eight A marks must have consecutive intervals in [0.30,2.00] s. At the last mark, apply the paired screens. In the aligned preceding closed minute, use all pairwise time differences within ±3 s. Reject the candidate if a closed 4 ms band holds at least four differences and at least one fifth of the smaller mark count. This tests for possible duplicated trains. It does not assign sources.

Set a common wait u in [3,480] s. Call the next inter-mark gap d. Fire only if d > u, at the last mark plus u + 10 s. Count every alert, correct or false. Each alert can match at most one B start 10–120 s later and each start can match once. The fixed rule uses u = 30 s and nominal clocks. Shifts of the issued alarms by ±120 s leave the risk set frozen. The earlier shift is deliberately noncausal. Neither is a permutation test.

The precision challenge adds a constant in [−5,5] s to the second tag per date, with opposite signs in the two directions. Recompute eligibility. In the [twelve closed bands](evidence/bands.csv), F alerts must survive the whole band at every shift. M alerts have any possible hit in the band. K of those possible hits belong to F. We deliberately overcount possibilities, even admitting all measured starts to this numerator. For an anchor x on the B clock and onset y, a signed shift s and wait must satisfy

    y − x − 130 ≤ s + u ≤ y − x − 20,     u < d.

[bands.py](bands.py) projects these inequalities onto each eligible B second, including its far boundary for a conservative bound. For compulsory alerts require eligibility at every such second and survival at the largest wait. Any real copy veto would also appear in an enlarged screen. Use B marks from −65 to +5 seconds, a count lower bound from −55 to −5 seconds, and differences within ±8 s. The spread of a cluster of differences is invariant under a clock translation. Thus failing to find a possible copy there suffices for inclusion in F.

If n alerts give h hits, h ≤ M and F + h ≤ n + K. Each hit outside F costs another alert. Every band satisfies 6M + 5K ≤ 5F, so 11h ≤ 5n. The [attaining assignment](evidence/attained.csv) uses 200 s and adds +5 s to the second clock except −5 s on 29 April 2014. The check applies the actual copy screen and one-to-one matching. This assignment was found with hindsight. Requiring B to pass again at issue changes which alarms count. A 203.669358 s wait with that additional guard at nominal clocks gives 1/1. The original precision limit does not cover that choice.

## Giving every target the best possible timing

Let o be the nominal offset of A minus B. Write t for the end of a candidate pause on A time. With delay d in [0,30] s and relative clock error e in [−5,5] s the required lead is

    10 ≤ y − (t + o + e + d) ≤ 120.

The union of feasible t is exactly [y−o−155, y−o−5]. Grant each target its own timing and unlimited warnings. Remove the regular train, copy, pressure-at-warning and 480 s conditions. Keep the fixed target list and the requirement that (t−30,t] contain no A mark. This includes the original rule as a special case. A detector may go quiet even if the animal continues clicking. Thus this is an upper bound on an opportunity in the table. It does not identify actual silence.

## Missing dives and returns at depth

29 December 2026, after [@YevgeniyMovsesov’s independent recount](https://github.com/DenisSergeevitch/whales2human/pull/5012#pullrequestreview-6549949304). The results were visible to the reviewer and to us. These are exploratory checks on the same seven pairs. Keep the original targets, alerts, fitted scores and audit lists fixed. No new audio was judged.

**Missing dives.** The [fault register](../../tools/known-faults.csv) lists `clicks-missing-dives`. Use the [three interior intervals from T-2438](../click-gaps/README.md#what-the-missing-dives-do-to-merged-results) as closed intervals in local seconds. They are [9653,13086] and [13650,17300] on sw14_119b and [27720,30156] on sw15_078c. The last lies beyond our 16346 s cut and that tag is outside the event panel. For each B start y set T = y−o on A. Drop a target in the sensitivity analysis only if (T−185,T−5] meets a listed interval on **A**. This is the union of every 30 s window we could inspect. Keep the reverse direction. Leave the list as recorded, without inserting clicks. Recompute the joint removal costs both for half of the retained list (round up) and for the original 28 final climbs.

**Return in one deep spell.** For consecutive A marks p, q an L-second gap can end in [p+L,q). Intersect with [T−155,T−5]. Equivalently, require q−p > L and T in [p+L+5,q+155). Use the wear boundaries as sentinels only for the opportunity count. A return requires two real bounding marks and every complete pressure bin indexed from floor(p) through floor(q) finite and ≥100 m. A shallower bin breaks the spell even when the next mark is deep. Missing depth alone cannot establish a crossing. Search all possible intervals and count each B start at most once per condition. Check L = 30 and 10 s. Vary only the return criterion to 80 and 120 m. This uses future observations and cannot be part of the warning.

**Time comparison.** Replace the terminal start with each integer B second at depth ≥100 m with the same paired anchor 23–610 s earlier and full A wear over the 180 s search region. For each direction multiply the fraction admitting a 30 s gap by its observed number of terminal starts and sum. Repeat after excluding intersections from both seconds and starts. Adjacent seconds overlap and dive phase can differ. This descriptive reference supplies no significance test.

## Checking the reduced lists

[interruptions.py](interruptions.py) removes the affected starts, then runs [the joint cost calculation](windows.py) on the remaining windows. [verify.py](verify.py) checks every entry using a separate identity. Suppose all f excluded targets already admit a gap. Deleting marks cannot make any of those gaps disappear. For every set of deletions, the full count therefore exceeds the retained count by exactly f. With the same actions and prices the minimum cost for k retained successes equals the original cost for k+f successes, even when windows overlap.

For final climbs f = 2, so [rows 29 and 30](evidence/budgets.csv) price 27 and 28 retained successes. For local starts f = 10, so row 120 prices 110. The direct calculation and this shift agree at all 54 and 220 demands including zero. If excluded targets were blocked, new clicks were inserted or the clocks were refitted, this argument would need to be checked again.

For the return counts the main calculation projects gaps onto possible start times. [The second parser's check](audit_departure.py) instead probes the first cutoff and every instant when a mark leaves the 30 or 10 s window. A quiet interval can begin only at such a point. It checks equal ranks at both ends, then uses the last break in the pressure history to test continuity. A gap lasting exactly L between marks cannot qualify, because the later mark falls inside the window.

## Counting an error once

Sort a stream's allowed cutoff windows [aᵢ,bᵢ] with both endpoints nondecreasing. For a selected t one must remove every mark in (t−L,t] to allow a gap of length L. Ignore all other limits. Choose cutoffs to reach at least k targets while paying for each distinct removed mark once.

* For a block i through j, what would one connected deletion cost? If aⱼ > bᵢ, every such span contains (bᵢ−L,aⱼ], which suffices. Otherwise choose the cheapest single cutoff in the common intersection [aⱼ,bᵢ]. Its minimum occurs at aⱼ or at x+L for a mark x. Those are the points where the cost can first fall.
* For each prefix ending at j either skip j or buy a connected block i..j and solve the remaining demand on the first i−1 slots. Demand zero costs zero. The minimum sum is exact. A set of purchased blocks achieves at least its promised coverage at no greater cost. Conversely, the connected components of any optimal deletion union can be assigned consecutive runs of targets. Both ends of the windows are ordered. If a component serves the extremes it serves everything between them. Different components have disjoint costs. Minimize over splits of demand between streams.
* [A second program](audit_windows.py) keeps the last selected cutoff s. Candidate times are aᵢ or x+L. Rounding left to the most recent candidate retains every covered window and cannot add a required mark. If B(t) counts marks through t, the next cutoff adds B(t)−max(B(s), B(t−L)) removals. The new targets have s < aᵢ ≤ t ≤ bᵢ. Keep the minimum previous price and minimum price minus B(s) for each previous rank and covered count. This avoids double charging.
* Among the 55 terminal targets, the minimum distance on the same timeline is 2,950 s. Each target can draw on only 180 s. At test price 31 the sum of max(0,31−price) across all 55 is 572. Therefore h possible warnings require at least 31h−572 removals. For h=28 this gives 296, and the first 28 prices attain it. Among the 229 local starts, several opportunities overlap. The sum of individual minima overstates the necessary number of removals.

## Six clicks

To rule out a gap throughout [a,b], we need to cover this whole range with marks. A click at x rules out cutoffs in [x,x+L). With timing uncertainty ±e its guaranteed interval is [x+e,x+L−e). For a connected block start at its leftmost cutoff. Choose the mark extending furthest to the right among those covering the first uncovered point. Repeat until the final right endpoint is covered. No single mark can cover two successive such probes. Hence the greedy price is exact. The same block recurrence applies because a connected covered demand must fit in one connected component of the union. A [reverse sweep](audit_protect.py) checks this price independently.

At L=30, test a,a+30,…,a+150. These six probes need six different marks. With e=1, six ordered times suffice if x₁+1 ≤ a, successive gaps are ≤28 s, and a+150 < x₆+29. [chain.py](chain.py) checks these inequalities on all 35 chosen groups. In the other direction, retaining only the proposed verified list and applying the removal algorithm to x+e and length L−2e gives the least number of failed validations that could spoil the guarantee. Unconfirmed marks are allowed to be wrong. No outcomes from that [review](review.md) have been collected.

This uses standard interval optimization. For comparison, [Chlamtáč et al. (S5012I)](../../SOURCES.md#s5012i-interval-hypergraphs) give polynomial algorithms for minimum union on interval hypergraphs in [Theorem 1.4](https://arxiv.org/pdf/1605.04284v1#page=3). Here each target chooses among cutoffs, a shared mark is charged once, and the reverse check must cover the entire cutoff range. The new result concerns the measured opportunity and audit budgets on these recordings. No priority claim for a general mathematical algorithm.

## One missing date

Post-review design, 29 December 2026, following [@vivogf’s proposal](https://github.com/DenisSergeevitch/whales2human/pull/5012#issuecomment-8190840710). Keep the 55 terminal targets, ±1 s margin, 35 protected groups and two-reader rule fixed. An unavailable date loses every mark from **both** directions on that date. Other selected marks are assumed valid. The separate seven-failure audit still allows any seven individual rejections.

**Selection.** The earlier minimum-cost allocation broke ties in favour of later dates. For each day [the new selection](allocation.py) first combines the two tag cost curves. If N targets are protected and 28 must survive, no day can contribute more than N−28. Truncate each daily curve at that cap and minimize total cost across dates. For equal costs choose the lexicographically smallest vector of counts in ascending date order, then ascending tag order within a date. Retain the actual indices from each stream's cover. Only the terminal 35-group choice with a one-second margin changes.

**Lower bound.** In date order the [numbers of protectable targets](evidence/date-loss.csv) are 2, 7, 5, 9, 5, 8 and 2. This includes a seventh mark for one of the eight targets on 31 March. Four dates together can supply at most 2+5+5+2 = 14 groups. Each of the other three may supply at most N−28. Thus N ≤ 14 + 3(N−28), so N ≥ 35. Equivalently, for N=34 the combined capacity is only 32. Each disjoint group costs at least six marks by the six probes. A fixed selection therefore needs at least 210. The count vector (2,7,5,7,5,7,2) attains it using six marks per group. No substitution after seeing a judgement is allowed.

**Checks.** [The count verifier](verify.py) recomputes availability from the margin diagonal and actual protection from the challenge diagonal. [The raw audit](audit_protect.py) walks the chosen marks backwards to check each cover. [The form simulation](blind.py) also scores seven trials with an entire date left blank. A lost date with seven groups and one further failure on another date can cost eight groups. No combined guarantee is claimed.

## One date and one more rejection

[@YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/5012#pullrequestreview-6549949304) suggested budgeting for a missing date and one additional rejection. Keep all 55 targets. Take one cover per protected climb and count a cover as lost if any of its required marks fails. To have 28 groups left after both losses, a selection of N must have at most N−29 groups per date. Summing the smaller of this cap and each date's [available groups](evidence/date-loss.csv) gives fewer than N for every N from 29 through 36. At 36 only 35 fit.

At N = 37 the cap of eight gives exactly (2,7,5,8,5,8,2). The eighth cover on 31 March costs seven marks. The other 36 cost six each, giving **223**. A larger selection would need at least 38 × 6 = 228. The [count verifier](verify.py) recomputes these prices from the diagonal of the ±1 s cover tables. This minimum applies to the stated class of fixed single covers. It leaves open designs with redundant checks. We have generated no additional listening forms.

## Shared-motion forecast

The original forecast differs from the one-alert test. On B's integer ten-second grid use A through floor(t+offsetB−offsetA−10) and B through t. Apply the deep-history and B motion screens at those respective cutoffs. Pressure for 180 s after t is needed to grade the outcome. Predict any new local start in [t+10,t+120]. Long pauses can trigger repeated forecasts. The [plan](protocol.md#first-score) specifies every feature, weighting, threshold and guard. In particular, the tentative increase of 0.10 uses the most recent eight regular marks within both tags' wear, passing the copy test. Age is between 30 and 480 s inclusive. Include opportunities with no signal. Keep the current B tag active or quiet.

Fit the probability using the other six blocks, with standardized training features and a 0.1 ridge penalty excluding the intercept. Clip to [0,1] and round predictions to the nearest millionth before the probability change. Each block weighs the same. Split each B time's weight among the eligible A tags. As sensitivity checks group recurring wearers across blocks 2 and 7 and across 3, 5 and 6, and separately shift non-reference tags in each group together by ±5 s. All of this conditions on retrospective wear and timing estimates.

For binary y, increasing p by v saves 2(y−p)v−v² in Brier loss. Zero outcomes cannot help. For positives the best possible saving is (1−p)². Sum over eligible signal rows with their weights. The 39 ungraded outcomes include 13 signal rows. When allowing any missing label, give every such row a positive outcome and recompute the weights on the enlarged grid with the predictions fixed. This deliberately favorable check can reach 0.005284, so the complete-label bound alone does not rule out the goal.

A separate check allows a different nonnegative, nondecreasing pre-clipping increase for **each directed pause**. [upper.py](upper.py) splits [0,1] into closed cells 0.0001 wide. Allow every positive to take its cell's top and every negative its bottom. Optimize over nondecreasing cell indices by prefix maxima with integer gains. This enlarges the feasible set and gives an upper bound of 0.004070001 rounded to nine decimals. The bound does not apply to forecasts that also decrease risk or change the baseline.

## Limits of the proofs

[Terminal.lean](Terminal.lean) proves the conditional deficit and six-click arguments. Its date-loss and minimum-cost lemmas take the coverage counts, date capacities and disjoint-check bound as premises. The replay verifies those premises. [RiseWarning.lean](RiseWarning.lean) proves the weighted inequality and the precision limit conditional on the band premises. [CheckRise.lean](CheckRise.lean) pins the conclusions, and the counts-only check compares the Lean constants to the evidence. Pressure extraction, composition of the pools, the general interval algorithms and physical attribution remain separate checks.
