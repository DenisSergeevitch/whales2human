# T-746 Later feeding marks did not rank the other whale's slowdown

## Corrected ranking after the plot audit

**Withdraw the 43.01% ceiling.** When the missing feeding marks
are restored, the best possible ranking among maximum-size matchings
reaches **51.69%**. The rule fixed in advance scores **47.90%**,
below the required 60%. Excluding affected dives gives too few
comparisons to decide by the original coverage rule.

[#3334](https://github.com/DenisSergeevitch/whales2human/pull/3334) · @TeaOwl with Codex · 26 December 2026 ·
[Repair plan](../../experiments/recency-repair-plan.md) ·
[Replay](../../experiments/README.md#t-746-buzz-recency).
This is a post hoc correction on four previously examined Norwegian
deployments. [The audit by @sergey-nechaev](../../experiments/buzz-marks/README.md)
already reported both corrected scores and ceilings. We check them
and separate the two ways an annotation changes the forecast.
See the [movement and hunting guide](../current/listener-summary.md)
and [listener comparisons](../current/listener-map.md).

### What the comparison measures

A buzz is a rapid click sequence associated with a prey chase.
Compare two four-minute histories of A with the same number of
minutes marked for buzz starts. Does B's absolute vertical travel
over the next minute decrease more, relative to its previous minute,
when the marked minutes on A occur later? Keep the [original
matching rules](#predict-at-bs-minute-boundary). The control moves
the outcome one minute earlier. Pool directions within each pair
of whales and give the four deployments equal weight.

On the [field team's plots](../../SOURCES.md#s300f-norwegian-depth-plots)
the blue circles indicate starts. Aligning to the 2019
[minute records](../../SOURCES.md#s160w-norway-2019-paired-tags)
recovers 140 missing positive minutes on 244a and 117 on 255b,
including 136 and 84 in the baseline. As an alternative, exclude
dives with at least five such minutes, removing 295 and 192 baseline
minutes respectively. Keep [double tags](../../SOURCES.md#s164f-double-deployments)
out as before. Never interpret an empty minute as proven silence.

| Version | 241 | 245 | 255 | 259 | All wins | Equal groups | Earlier | Maximum-size range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Published | 26/46 | 6/17 | 8/16 | 7/25 | 47/104 | 42.45% | 42.74% | 32.75–43.01% |
| Filled | 26/46 | 8/17 | 18/30 | 7/25 | 59/118 | 47.90% | 46.29% | 36.23–51.69% |
| Dives excluded | 26/46 | 5/9 | 5/8 | 7/25 | 43/88 | 50.64% | 41.92% | 41.50–51.94% |

Filling yields two groups over half and only 1.60 percentage points
above the earlier comparison. We required three groups and five
points. Dropping dives leaves only two groups with ten comparisons,
below the minimum of three. The exclusion score is descriptive.
With one group omitted, filled scores run from 43.86% to 54.53%,
exclusion scores from 46.69% to 58.19%. Disjoint windows give
54.77% and 51.36%. Raw next travel gives 47.78% and 48.43%.

The range uses the largest possible number of pairs first, then
the fewest and most wins at that size. For groups 245 and 255 the
filled bounds are 7–8 of 17 and 13–21 of 30. Excluding dives gives
5 of 9 and 4–5 of 8. The other two ranges stay as originally reported.
These limits concern pair selection. They are not confidence intervals.

### Which whale's marks mattered?

We expected the larger effect from repairing A's four-minute cue.
It came from B's previous mark, which decides which minutes can be
paired. Repair only A and the score rises **2.96 points** to 45.42%.
Repair only B and it rises **3.28 points** to 45.73%. The effects
do not add exactly because group denominators change (interaction
−0.80 points). Only one tag per affected deployment needs repair.
This makes it possible to change one role at a time by direction.

The cells below show wins / comparisons relative to the published
matching. Each comparison is identified by B and its ordered pair
of target minutes. Excluding dives added no pairs.

| B | Filled, kept | Filled, lost | Filled, added | Excluded dives, kept | Excluded dives, lost |
| --- | ---: | ---: | ---: | ---: | ---: |
| 244a | 3/5 | 1/5 | 1/2 | 3/3 | 1/7 |
| 245a | 1/6 | 1/1 | 3/4 | 2/6 | 0/1 |
| 255b | 3/6 | 1/4 | 3/6 | 1/2 | 3/8 |
| 255c | 1/3 | 3/3 | 11/15 | 4/6 | 0/0 |

On 244a, one added comparison (rows 32881 and 32875) favors
recent marks, −22.01 vs +25.96 m. Another (32925 and 32932)
goes the other way, +5.95 vs −10.32 m. The cue on 245a is unchanged.

### Coverage and limits

Starting from 8,774 B minutes, both runs lose 3,450 at the edges.
Filled / excluded counts then lose 1,380 / 1,899 to baseline masks,
zero to other missing values, 1,063 / 974 to shallow depth and
1,890 / 1,602 to equal half counts. Of 991 / 849 eligible targets,
236 / 176 enter greedy comparisons. Only the original 245a comparison
below matches both depths within 100 m and both steps within 10 m.
Shared dive phase and prey remain alternatives. The plots and table
draw on the same recordings. The marks cannot establish that another
whale heard anything. Test new pairs with closely matched movement,
verified starts and measured sound arrivals.

Using the same plot alignment, Codex separately counted starts in
minute windows and rebuilt the greedy choices with decimal times.
All 310 comparisons across the three versions agreed. Minimum-cost
flow reproduced every maximum size and both bounds. The unmodified
input reproduced the archived #746 output byte for byte.

## Original results before the plot audit

**Retire this ranking rule.** Holding the number of buzz-positive
minutes fixed, the later pattern picked the smaller change in travel
47 times in 104 comparisons. Giving the four deployments equal weight
yields **42.45%**, below 50% and the 60% target. Even choosing pairs
with knowledge of the answers reached at most 43.01% when retaining
the largest possible number of comparisons.

Matching broad dive phases left large depth differences. Only one of
175 possible comparisons matched both depths within 100 m and both
one-minute steps within 10 m. Whether timing helps when both animals
are closely matched in movement and depth remains open.

@TeaOwl with Codex · exploratory · [Plan](../../experiments/buzz-recency-746-plan.md)
· [Replay](../../experiments/README.md#t-746-buzz-recency)
· [T01](../current/dive-intention.md)

## What changed from earlier tests?

[#191](https://github.com/DenisSergeevitch/whales2human/pull/191)
looked at surface departures and
[#621](https://github.com/DenisSergeevitch/whales2human/pull/621)
at ordering on one wearer. After the simultaneous comparison in
[#739](https://github.com/DenisSergeevitch/whales2human/pull/739)
we asked whether later feeding activity predicts less vertical travel
by a submerged companion. A persistent prey patch could sustain
feeding. Shared dive phase could explain both records.

Use the four 2019 pairs from [T-368](../failed/buzz-direction.md)
and [Wensveen et al., S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
Use distinct wearers, excluding [double deployments](../../SOURCES.md#s164f-double-deployments).
All deployments were previously examined. No training. Keep overnight
minutes and both directions together by deployment. Rely on the team's
attribution of buzz starts to wearers. These flags contain no individual
pulses for checking echoes, distance or receipt. Zero denotes a recorded
negative flag. No missing label is treated as silence.

## Predict at B's minute boundary

Use A's last four fully completed minutes. The latest ends between
zero and just under 60 seconds before prediction. Compare histories
with more flagged minutes in the last half (recent) against more
in the first half (older), within the same ordered pair and total
flag count. This measures timing at fixed occupied-minute count.
A positive minute could contain multiple starts.

Use B depth at least 20 m. Require baseline masks and finite depths
in both four-minute histories, known history flags and baseline depth
samples at prediction and one minute later. Future coverage enters
only retrospective eligibility. Match B's previous flag and both
vertical directions. Steps within ±20 m are level. For B take depth
at prediction minus one minute earlier. For A use the start depths
of the last two completed minutes. Keep times 5–60 minutes apart.
Minimize mismatch greedily by total absolute depth difference plus
twice the total absolute signed-step difference, breaking ties by
recent then older target time. Never reuse a B target within direction.

Travel is absolute change between consecutive depth samples in metres.
Predict that next travel minus previous travel is smaller on the recent
side. The placebo compares previous travel minus the travel before
that. It shares a term with the main score and can overlap the cue.
This is a retrospective ranking of two forecasts made from local
histories. Finding a counterpart later in the record is not available
to a live predictor.

## Coverage and scores

Of 8,774 B rows, 3,450 lacked grid coverage, 1,380 failed the baseline
mask, zero further rows lacked valid measurements, 1,063 were shallow
and 1,959 had equal half counts. Of 462 recent and 460 older histories,
714 could not be paired by the greedy rule. The 104 selected comparisons
include 20 with one flagged minute, eight with two and 76 with three.
No ties. Direction entries name B and give wins over comparisons.

| Pair | Direction 1 | Direction 2 | Main | Next travel alone | Placebo | Disjoint windows |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 241 | 241a 11/23 | 241b 15/23 | 26/46 | 24/46 | 18/46 | 10/22 |
| 245 | 244a 4/10 | 245a 2/7 | 6/17 | 10/17 | 10/17 | 4/10 |
| 255 | 255b 4/10 | 255c 4/6 | 8/16 | 7/16 | 4/16 | 2/7 |
| 259 | 259a 3/12 | 259b 4/13 | 7/25 | 9/25 | 12/25 | 5/10 |
| Equal deployments | | | 42.45% | 47.69% | 42.74% | 41.01% |

All four cleared ten comparisons. Only 241 exceeded half. The score
missed the required five-point margin over placebo. Leaving out one
deployment gave 37.76–47.27%. Disjoint means keeping greedy matches
in cost order only when neither six-sample B window touches another
selected window within that direction, including its partner. These
remain four groups. Repeated minutes cannot support binomial precision.

For B on 241b, recent row 29250 increased travel by 12.72 m while
older row 29198 reduced it by 9.15 m. Conversely rows 30044 and 30088
gave −11.16 and +8.41 m. These are original mtab row names.

## Could another matching rescue the rule?

[After scoring](../../experiments/buzz-recency-check.md) we joined
eligible recent and older times as a bipartite graph. Within each
connected component recursively skip each recent target or use any
free older neighbor. Keep the largest pair count, then the smallest
and largest possible wins at that count. Components and directions
have separate target sets, so these extrema add within deployments.

| Deployment | Candidate pairs | Maximum retained | Wins at maximum |
| --- | ---: | ---: | ---: |
| 241 | 83 | 47 | 19–29 |
| 245 | 24 | 17 | 5–6 |
| 255 | 31 | 17 | 7–8 |
| 259 | 37 | 25 | 5–7 |

Equal-weight scores range from 32.75% to 43.01%. This bound applies
to maximum-size matchings only. A separate local implementation used
decimal clock arithmetic, rebuilt all 104 greedy decisions and checked
the extrema by minimum-cost flow on the same records.

Median absolute depth mismatches were 190.7 m for A and 243.8 m for
B. Median signed-step mismatches in absolute value were 21.7 m on
each. The only close comparison by the additional thresholds above
was 245a rows 33777 and 33771. Travel changed by +5.36 and −5.96 m
respectively. It was already selected. For a new test, collect enough
independent close comparisons with measured sound arrival to separate
timing from a change in feeding depth.
