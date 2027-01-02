# T-2606 · Does a repeat predict a faster search on the other tag?

**Inconclusive.** The repeat won 58.6% of comparisons when each of
three dates got an equal vote. With one second added to the second
clock that fell to 48.7%, below the planned 50% guard. Even keeping
the same two events in a comparison did not preserve the lead.

@alexalexalex333000-ctrl with Codex · [#2606](https://github.com/DenisSergeevitch/whales2human/pull/2606) · 24 December 2026
· [Frozen plan](https://github.com/alexalexalex333000-ctrl/whales2human/commit/c6a10899a306efcd687b844f35eb04b8eb63a1a7)
· [Replay](../../experiments/README.md#repeat-versus-single)
· [Matches and misses](../../experiments/repeat-pace/matches.csv)
· [All clocks](../../experiments/repeat-pace/results.csv)

## Why ask again?

[#2582](https://github.com/alexalexalex333000-ctrl/whales2human/blob/322aabc2e0448421d599ebc4c1345c2cf80c2bcf/theories/failed/buzz-search.md)
found that always forecasting 2% shorter search intervals worked
better **before** the apparent buzz on its two main dates. Perhaps a
second attempt soon after the first tells a neighbour more about a
productive patch. Alternatively both are already searching intensively.
[#179](../failed/repeated-buzz.md) tested reversals, [#1582](../failed/buzz-spacing-motion.md)
vertical travel and [#1655](../failed/buzz-next-move.md) dive transitions.
We compare **two apparent feeding attempts**, one with a recent
predecessor and one without, and ask which predicts more shortening
of B's ordinary gaps. No data split can make these encounters new.

## Prediction and comparison

At t+1 s, tag A has listed ten successive gaps under 50 ms starting
at t. A repeat has another such start 30–90 s before t. A single
has none listed within 90 s. Abstain on closer starts and long breaks.
B is the other tag, already clicking at depth. Compare its median
ordinary interval in the 10 s before t with that 3–13 s after t.
Shortening is the percentage decrease from its earlier median.

Match within direction on time, B's depth, recent vertical movement
and prior interval. Freeze eligibility and matches without later
outcomes. A comparison wins if shortening is larger after the repeat.
The rival picks whichever already shortened more across the two
preceding ten-second windows. This tests relative ordering within
retrospectively matched cases. It cannot pick the match live.

| Deployment group | Matched | Complete | Repeat wins | Prior trend wins | Repeat minus single after, pp | Same difference before, pp |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2003-09-10 Mediterranean 253 | 19 | 14 | 9 | 8 | +11.29 | +3.50 |
| 2018-05-20 Dominica 140 | 56 | 49 | 22 | 25 | +1.45 | −1.77 |
| 2019-08-29 Norway 241 | 21 | 21 | 14 | 9 | +4.86 | +0.98 |
| 2019-09-12 Norway 255 | 1 | 0 | — | — | — | — |
| 2019-09-16 Norway 259 | 5 | 4 | 3 | 2 | +11.63 | −6.15 |

The last two groups, both promising in #2582, missed the planned
minimum of five complete comparisons. We kept them outside the main
score. On 255 only four singles qualified against 34 repeats. The
only match lacked a later outcome for the single. [All gates](../../experiments/repeat-pace/gates.csv)
count candidate starts per directed pair. No replacement for missing
follow-up. No missing outcome counted as silence.

With equal weight for each qualifying date, repeat 58.62% versus
prior trend 50.34%, mean difference in shortening +5.87 percentage
points after versus +0.90 before. The nominal gates passed. Leaving
one date out gives 54.59–65.48%. Counting all 12 missing comparisons
as losses or wins gives 51.11–64.05% on these same dates.
Two of eight sign flips of the three date margins were at least as
favorable (one-sided 0.25, descriptive only). Even the most extreme
three-date result cannot beat 1/8 by this method.

**A win need not be an acceleration.** In an additional descriptive
count the repeat won 45/84 pooled comparisons versus 42/84 for the
rival. B actually shortened its gaps in 44/84 repeat and 45/84 single
windows. Eleven of the 45 wins involved no shortening after the repeat.
On Dominica, b→a runs 154 vs 153 lost by 36.27 points. On 241,
a→b runs 508 vs 506 lost by 28.29 points despite a 23.36 point lead
beforehand. Median prior B depth changes (repeat, single) in metres
were (+0.85, +0.06), (−1.56, −1.92), (−1.79, −2.08) in table order.

## Trying to break the result

- Excluding subsequent rapid B gaps left 59.68%. For second-clock
  shifts of −2, −1, +1 and +2 s the scores were 58.62%, 62.27%,
  48.74% and 49.01%. At −2 s group 259 also qualified. The two
  positive shifts failed. Perturbations test sensitivity, without
  claiming the clocks were actually wrong by that much.
- [After seeing this](../../experiments/repeat-pace/diagnostic.md),
  we held the exact repeat and control IDs common to 0 and +1 s.
  Across the three dates 12 complete matches dropped out and 14 entered.
  Of the 72 shared comparisons, 8 reversed. Repeat wins changed from
  7 to 5 of 11, 20 to 22 of 42 and 12 to 10 of 19. Equal date weights
  give **58.14% to 50.16%**. Thus remeasurement alone matters on
  this selected subset. Examples include 253 c→a 98 vs 93 and
  241 a→b 580 vs 573.
- In the Mediterranean all 14 complete matches use c as A. Ten
  distinct repeat starts supply those 14 views. Giving each repeat
  equal weight within that day gives 60% instead of 64.29%. The
  pairwise clock shifts for the trio stress each comparison separately
  and do not define a single physical three-clock correction.

## What remains unknown

[Marques et al. and the multi-site field and annotation teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
supply times and depths. Every date overlaps #2582 and the extended
[#2066](../failed/buzz-after-buzz.md) analysis, the three Norwegian
deployments also overlap #179. The [plan](../../experiments/repeat-pace/plan.md)
specifies tag views, clocks and all gates. No waveforms here to check
echoes, masking, direct arrivals or detector delay. Two lists may contain
the same clicks. A fast run need not be a capture attempt. Neither
identity at each event nor hearing is established. Norway includes
exposure periods. Shared prey, residual motion, detection and timing
uncertainty remain. No listener or translation claim.

Use new independent dates with separately assigned outgoing clicks and
measured arrivals at B. Anchor B's own search to those arrivals, match
pre-arrival changes and check whether any gain survives the measured
timing uncertainty. More views of the same runs cannot settle this.
