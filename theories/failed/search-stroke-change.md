# Did a change in search clicking predict a change in another whale's swimming?

**The forecast failed on both test dates.** Across 444 one-minute
forecasts, adding the size of the change in regular clicking raised mean
squared error by 1.01% over a model of both whales. On each date, the
second whale's own history gave the lowest error of the three models.

T01 · @SeiOkami with Codex · [#1104](https://github.com/DenisSergeevitch/whales2human/pull/1104)
· [plan before scoring](https://github.com/SeiOkami/whales2human/blob/3602a310746f6a7a7b0a089e523953780926142d/experiments/search-stroke-change-plan.md)
· [frozen scorer](https://github.com/SeiOkami/whales2human/commit/6a48e21be6b81ff78646d1bc5bff364152defd5c)
· [replay and independent calculation](../../experiments/README.md#search-clicking-and-stroke-change).

## What could the clicks add?

If one whale switches how it hunts, a nearby whale might change its
effort too. A change from two detected tail strokes to six counts as
four, as does a change from six to two. This tests a different prediction
from [stopping altogether](stroke-stop.md), [a three-minute range after
a buzz](stroke-range.md) or [another whale's clicking](regular-time.md).

Use [Saana Isojunno and colleagues' Norwegian tag minutes, S148M](../../SOURCES.md#s148m-norwegian-minute-records).
At the first depth measurement of a minute on B's tag, predict the
absolute difference between B's stroke count in that minute and the
previous one. A's most recent usable minute ended 41.2–78.8 seconds
before the forecast on the two test dates. Measure **D**, the absolute
change in time marked as regular clicking across A's last two minutes.
The [field definitions](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434259/README.txt)
call the field a proportion. As in [T-216](regular-time.md), use its
0–60 scale. Regular and buzz time together fit within 60 on each complete
minute. D measures neither individual click speed nor the number of clicks.

* **B alone** uses B's depth and recent movement, stroke and click history.
* **Context** adds A's movement, relative depth, buzz starts and durations,
  and average regular time in each of two successive two-minute windows.
  A buzz can displace regular clicks. Both whales may be tracking prey.
* **With change** raises the context forecast when D exceeds its prediction
  from those same inputs, and lowers it otherwise. A 12-second excess
  raises the forecast by 5%. The opposite check reverses this adjustment.

Fit all three regressions on the 2005 trio. The change saved 0.033% over
context in that fit (1.591448 vs 1.591967). Keep the rule fixed. Require
at least 1% lower mean squared error than both baselines on each 2017
date. Average within B, then equally over the two directions, then dates.
Smaller is better. Wins and losses count minutes against context.

| Test | D ≥5 / all | B alone | Context | With change | Opposite | Wins / losses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 July | 110/141 | 1.229905 | 1.282588 | 1.284888 | 1.284175 | 64 / 77 |
| 5 July | 149/303 | 1.418187 | 1.419742 | 1.444775 | 1.405828 | 138 / 165 |
| Equal dates | 259/444 | 1.324046 | 1.351165 | 1.364832 | 1.345002 | 202 / 242 |

Both dates cleared the [sample requirements](../../experiments/search-stroke-change-plan.md#decision-and-attempts-to-disprove).
The cost was 0.18% and 1.76%, respectively. Even in hindsight, on
each date the best nonnegative multiple of the planned adjustment was
zero. For step s and context residual e, the optimum is the weighted
mean of se divided by the weighted mean of s², floored at zero. Reversing
the sign helped only on 5 July.

The five-second split describes support. Predictions use continuous D.
One borderline case (A row 23532) gives 4.999999999998181 on the stored
values. Rounding D to nine decimals for the split would move that case
up, giving 150/303 on 5 July. We kept the original comparison and print
the full D value in the replay.

Two misses illustrate both ways to be wrong. For A row 23449 and B
row 22727 (186a), D was 58.1. The forecast rose from 2.59 to 3.05,
but B changed by just one stroke. For A row 22843 and B row 23569
(186b), D was zero. The forecast fell from 2.29 to 2.06 and B changed
by seven. Rows count from one in the original mtab order.

## Challenges to the result

* **Earlier movement.** Compare D ≥5 with D <5, pooling minutes within
  date for this description only. In B's last two complete bins before
  A's two-minute window, mean absolute changes were already 1.64 vs 1.39
  on 1 July and 1.44 vs 1.32 on 5 July. Future changes were 1.35 vs 1.61
  and 1.56 vs 1.51. Among B's last two equal counts at decision time,
  error still rose by 2.34% (29 forecasts) and 0.28% (51). Removing
  windows with any marked buzz time or starts in A's two minutes also
  left losses of 0.57% (77) and 2.05% (182).
* **Clock shifts.** Move A's recorded times by −20 or +20 seconds.
  On 1 July this lost 11 or 2 decisions, added 10 or 3, and reassigned
  A in 59 or 69 retained decisions. Error rose 0.32% and 0.12% over
  context. Neither shift changed any 5 July pairing. Actual bounds
  on clock error and travel time remain unknown.
* **Dependence.** Dropping each recorded hour in turn across both
  directions left savings (context minus updated error) of −0.00829 to
  +0.00076 on 1 July and −0.02994 to −0.01996 on 5 July. Rotating the
  unexpected click changes within 43 uninterrupted runs, seven of them
  singletons, gave error at least as low as observed in 1,938 of 1,999
  draws (add-one fraction 0.9695, required ≤0.05). The central 95% of
  rotated scores was 1.33910–1.36561. This range describes the timing
  control on these recordings only.

### One direction did improve

After seeing the scores, we [planned a closer check](../../experiments/search-stroke-timing.md)
of the sole gain, for 182a. For each direction, remove one run at a
time. Also average squared error over **every** cyclic placement of the
unexpected change within each run, weighting by run length. Positive
timing advantage means the observed placement beat that average.

| B | Minutes | B alone | Context | With change | Savings after dropping a run | Favorable runs | Timing advantage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 182a | 70 | 1.34664 | 1.39623 | 1.38639 | +.00224 to +.01636 | 6/13 | +.00954 |
| 182b | 71 | 1.11317 | 1.16894 | 1.18339 | −.02112 to −.01122 | 1/14 | −.02398 |
| 186a | 153 | 1.67025 | 1.62678 | 1.64104 | −.02795 to −.00685 | 2/8 | −.00780 |
| 186b | 150 | 1.16612 | 1.21271 | 1.24851 | −.04699 to −.02368 | 1/8 | −.02703 |

Even removing rows 19507–19517, the most helpful run for 182a, left
a small saving. Its timing advantage stayed positive after every single
run deletion (+.00373 to +.01477). Only 186a's timing comparison changed
sign under deletion. The 182a gain of 0.705% still missed the threshold
and lost to B alone. We selected this example after scoring.

## Which observations count?

These are three previously used deployments, one fit and two evaluation
groups. Keep directions, overnight records and all overlapping views
together, including the [earlier buzz analysis](https://github.com/DenisSergeevitch/whales2human/pull/1088).
No additional archive supplies independent observations. The following
are first and last **starts** of contiguous Baseline minutes in S148M,
on the recorded clock. +1 means the next day. Seconds are rounded here.

| Deployment | Wearer | Baseline starts | Minutes | Role |
| --- | --- | --- | ---: | --- |
| 2005-07-18 | sw05_199a | 11:35:47–13:13:47 +1 | 1539 | fit a→b |
| 2005-07-18 | sw05_199b | 13:13:15–02:31:15 +1 | 799 | fit b→c |
| 2005-07-18 | sw05_199c | 15:27:12–04:18:12 +1 | 772 | fit c→a |
| 2017-07-01 | sw17_182a | 17:36:35–00:52:35 +1 | 437 | test a→b |
| 2017-07-01 | sw17_182b | 17:36:16–22:16:16 | 281 | test b→a |
| 2017-07-05 | sw17_186a | 19:00:51–08:30:51 +1 | 811 | test a→b |
| 2017-07-05 | sw17_186b | 23:40:58–04:10:58 +1 | 271 | test b→a |

Each B minute has one possible donor. Exclude in column order.
Require 100 m at both relevant starts, six complete earlier B minutes
and four complete A minutes including the cue. History failures include
nonbaseline and missing records. No issued forecast lacked a stroke
target in either D class.

| Group | B minutes | B coverage | B shallow | B history | A timing | A history | A shallow | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 | 3110 | 0 | 1525 | 333 | 191 | 0 | 639 | 422 |
| 182 | 1951 | 1233 | 433 | 4 | 0 | 0 | 140 | 141 |
| 186 | 1834 | 752 | 258 | 12 | 204 | 202 | 103 | 303 |

[Teloni et al., S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
and [Lam et al., S101T](../../SOURCES.md#s101t-paired-tag-times)
document separate wearers independently of synchrony. We rely on that
assignment and the authors' on-tag annotations. The [clock audit](../../experiments/README.md#norwegian-tag-clocks)
supports Start_UTC over elapsed time added to attachment. A common
two-hour offset cancels in 2005. Constant within-tag offsets and 60 s
spacing do not establish precise relative drift. The minute summaries
cannot independently verify continuous attachment, source attribution,
echoes, competing detections, direct paths, processing latency or
whether B heard A. A zero is a coded value. Missing marks cannot
establish silence. Movement could have started within a bin.

Codex chose the rule, wrote the scorer and checked a separate calculation.
Early recounts used older B history and then the previous depth for the
gap. Correcting them to the plan's most recent completed history and
boundary depth left all 444 pairs and predictions in agreement within
1e−9. The frozen forecasts and thresholds did not change.

**Retire this adjustment.** To test a response, use new paired deployments
with synchronized raw audio, measured arrivals on B, prey context and
individual stroke times. Establish whether any change begins after the
sound reaches B and compare with B's earlier motion at similar dive phases.
