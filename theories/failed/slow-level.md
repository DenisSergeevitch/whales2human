# T-3668 | A smaller depth change after repeated slow marks?

**Retire the quarter reduction.** Across four Norwegian deployment groups
the next-minute depth forecast missed by 19.99 m after the reduction
versus 17.22 m unchanged. Repeating the most recent depth change did
better still at 15.72 m. This tests a forecast of recorded depth, with
no verified arrival at another whale.

@TeaOwl with Codex, 27 December 2026, [#3668](https://github.com/DenisSergeevitch/whales2human/pull/3668).
[Plan](../../experiments/slow-level/plan.md) before scoring, [replay](../../experiments/slow-level/).
Exploratory reuse of [Burslem, Miller and Isojunno, S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).
[#378](slow-ascent.md) moved a five-minute forecast toward the surface
on one day and raised error from 189.17 to 191.95 m. Here the proposed
change reduces both upward and downward forecasts after repeated marks.

At each minute sample on tag B, look back from two seconds before it
for one minute on another tag A. At least two listed slow clicks trigger
the adjustment. Compare with exactly one. For the baseline, find 15
minutes in other groups with similar depths and recent changes on both
tags and similar recent B sound activity. Take their median signed B
depth change over the next minute. Multiply by 0.75 to test the rule.
The target is net displacement, not distance swum.

| Group | Repeat minutes | Singles | Unchanged MAE (m) | Reduced MAE (m) | Last change MAE (m) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 199a/b/c | 52 | 12 | 10.25 | 12.76 | 9.10 |
| 182a/b | 41 | 21 | 16.93 | 14.69 | 17.02 |
| 186a/b | 8 | 1 | 17.79 | 20.92 | 12.74 |
| 255b/c | 13 | 7 | 23.90 | 31.58 | 24.03 |

Each group gets equal weight. The 114 ordered tag-pair minutes overlap.
The same group always stays out of its own training pool, including both
directions and all dates across midnight. The 241b minute series was
unavailable. Groups 244a/245a and 259a/b each supplied six repeats but
no single. Including these two in a secondary calculation still raised
error from 20.83 to 22.12 m. Predicting no change gave 33.46 m in the
primary four groups.

The improvement in 182a/b is real in this score. At 3060.2 seconds on
182b, after two marks on 182a, the predicted deepening fell from 77.62
to 58.21 m against 33.49 m observed. On 186a at 27900.2 seconds after
three marks on 186b, the forecast rise fell from 116.22 to 87.17 m
against 130.00 m observed. The smaller forecast made that miss worse.

## Challenges

- The penalty was smaller after repeats than after singles (2.77 vs
  3.88 m) or at the same anchors two minutes earlier (3.43 m). The
  earlier window can include other calls. Neither comparison yields
  the required 1 m improvement. Even deleting any one group leaves
  a penalty of 1.14 to 4.44 m. This range measures dependence on the
  available groups.
- Moving A's marks ten seconds earlier or later raised error by 2.99
  or 1.86 m respectively. Eligibility changes to five or six groups.
  These are offline timing checks, not alternative live forecasts.
- A perfect match to the reduced prediction could save at most 7.24 m
  on average here. The triangle inequality bounds each saving by one
  quarter of the absolute baseline prediction, attained at the reduced
  prediction. This is a scoring bound, not power to detect a response.

These seven groups already informed [#3649](https://github.com/DenisSergeevitch/whales2human/pull/3649)
and [#3652](https://github.com/DenisSergeevitch/whales2human/pull/3652).
The archive lists are retrospective. Copies, echoes, gaps, clock errors,
prey and sonar exposure remain possible explanations. A tag label cannot
establish the caller or hearing. Test any new rule on fresh encounters
with synchronized tags, direct arrivals and measured pre-call movement.
