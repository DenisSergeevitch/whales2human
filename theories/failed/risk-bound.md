# T-932 · Changing the weight cannot rescue the #156 warning

[The warning](timing-risk.md) asks whether an unusual interval in A
warns that B's third click will miss its predicted time by more than
30 ms. On 509 earlier cases, even tuning the weight with the answers
in hand could save at most **.001462** Brier units against a target of
.005. On six later dates the original adjustment worsened the forecast
on five. Retire this particular tuning strategy.

[Plan and chronology](../../experiments/risk-bound-plan.md) · [Replay](../../experiments/README.md#reweighting-the-third-click-warning)
· [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues).
Exploratory. We knew the development result. The local development
audit preceded the extension plan. The branch mirrors that plan after
scoring. [#346](https://github.com/DenisSergeevitch/whales2human/pull/346)
and [#804](https://github.com/DenisSergeevitch/whales2human/pull/804)
concern timing in milliseconds. Here we score a probability of error.

## What is held fixed?

At B's second click, use [#88's cases](third-click.md). A's third mark
must precede B's start by at least 100 ms on the tag. For each query,
15 peers from other dates match prior rhythm, start times and activity.
Their median second gap in B sets the target time. A miss is strictly
more than 30 ms away. The baseline p is the fraction of these same
peers missing that time. This in-sample fraction can understate risk.

Flag A if its second gap deviates from its peer median by more than
the median absolute deviation. Let n be the number of peers sharing
the flag and d their miss rate minus p. Use d = 0 for an empty cell.
The original adjustment predicts p + wd with w = n/(n+5).

For outcome y, the Brier improvement is 2wd(y−p) − w²d². Average by
date, weighting each case by the reciprocal of its date's count times
the reciprocal of the number of dates. Within each (flag, n) group
sum weighted d(y−p) and d² to get B and C. The best weight is B/C
clipped to [0,1], with zero gain when C is zero. These independent
choices include any common nonnegative pseudocount in place of five.
The maximum is a **bound**, computed with knowledge of the test answers.
It does not cover changing the peers, timing threshold or flag.

## Forecasts and controls

| Sample | Misses | Baseline | Flag | Rotated | Upper bound on gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original seven dates | 159/509 | .167958 | .168675 | .175879 | .001461830 |
| Six later dates | 19/133 | .082434 | .086869 | .082586 | .000001405 |
| Alternate tags, five dates | 6/74 | .043189 | .046145 | .045224 | .000034903 |

We reproduced [TeaOwl's revision](https://github.com/TeaOwl/whales2human/commit/4e321d8d95011ece480d6879f47d7b8cd2ac81c9).
A separate parser rebuilt all 509 triples, 133 rotation groups and
individual losses to within 3e−16. A bounded least squares calculation
checked the rational bound. Allowing different weights by date too
gives .007697 on development. The bound depends on keeping the same
weight across dates for a given flag and size.

Use all 509 earlier cases as the only reference for each later forecast.
These dates have already appeared in the project. Of 592 calls on six
tags (40 recording groups), exclude 246 without an adjacent other role,
31 without prior B, 141 short leads, two possible copies, 27 stale
histories, nine tied starts and three invalid prefixes. All 133 remaining
cases had marked third clicks within range. Nonzero circular shifts within
recording and directed role pair move flags in mixed groups covering 72
of 133 cases across a design with 52 groups. Average losses over offsets,
keeping singletons fixed. The earlier constant 159/509 scores .149670.

Only 24 April 2016 improved (.078222 to .061375), and rotation did
better there (.060686). On S01 row 2780 the flag raises risk from 2/15
to 5/36 despite no miss. All six fixed-fit date deletions lose, with
gains from −.008692 to −.001246. On alternative views 349 calls in 36
recordings gave 74 opportunities. No sw133a case qualified. The same
winning day recurs and 30 cases are shared. Never pool the two samples.

## Why refitting changes the question

When 2 March 2015 is removed only from scoring, the remaining 185
development cases show 39 misses and gain −.001389 as reported. When
also excluded from training, their reference medians can move. Thirty
new misses and seven lost ones give 62 misses. Gain becomes +.008921
but rotation beats the warning (.224164 vs .224443). This does not
contradict the fixed-fit result. A post hoc refit dropping both dates
with the same [S82R](../../SOURCES.md#s82r-recording-identifiers) wearer
name on sw078a and sw085a gave −.007338 over 402 cases.

B is already calling. Later annotation determines whether its third click
is scorable. Local labels can be wrong, windows overlap and recorder
arrival does not establish an arrival at B. An independent test would
need localized callers and externally calibrated timing uncertainty.
