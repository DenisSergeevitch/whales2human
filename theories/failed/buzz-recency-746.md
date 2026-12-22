# T-746 Later feeding marks did not rank the other whale's slowdown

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
