# Ten exceptions to a fixed ray in the second exchange

[T-3389](https://github.com/DenisSergeevitch/whales2human/pull/3389)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory
· [Plan](../../experiments/ray-curvature/plan.md)
· [Derivation](../../experiments/ray-curvature/curvature-method.md)
· [Replay](../../experiments/ray-curvature/README.md)

**Dropping one questionable click pair cannot explain the discrepancy.**
In one exchange a speed bound alone requires three of 156 linked
pairs to depart from a single fixed ray. In the other it requires
eight of 226. Adding bounded acceleration and a 500 m minimum range
raises the second requirement to **ten**. Even nine arbitrary
deletions leave a contradiction in that model.

A fixed ray uses the same route on each recorder for every emission.
For example, A could always mark the direct pulse and B always a
reflection in a fixed planar surface. With a stationary source this
makes each tag's travel time a smooth function of its own position.
A difference between consecutive delays can violate the speed limit.
Three delays can each pass that test in pairs while the middle
observation bends away from its neighbors too sharply.

## Two different deletion questions

Keep all links fixed. V and A are maximum receiver speed and
acceleration in m/s and m/s². The timing error is per arrival.
The left number uses speed alone, at any range. The right adds
acceleration and **at least 500 m throughout** to the point or image
that supplies each ray. All these budgets are illustrative.

| Exchange | V | A | Error (ms) | Linked marks, speed → both | Whole linked series, speed → both |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 5 | 2 | 0.5 | 3 → 3 | 1 → 1 |
| 1 | 5 | 2 | 1 | 0 → 0 | 0 → 0 |
| 1 | 10 | 10 | 0.5 | 3 → 3 | 1 → 1 |
| 1 | 10 | 10 | 1 | 0 → 0 | 0 → 0 |
| 2 | 5 | 2 | 0.5 | 8 → 10 | 3 → 4 |
| 2 | 5 | 2 | 1 | 3 → 5 | 1 → 3 |
| 2 | 10 | 10 | 0.5 | 5 → 8 | 2 → 2 |
| 2 | 10 | 10 | 1 | 2 → 3 | 1 → 1 |

These are exact minimum deletions for the pair and triple inequalities.
They give **lower bounds** on exceptions to physical paths. Whole-series
deletion is a separate calculation, removing every pair in each
selected series. In the first exchange one series can clear every
listed conflict, and 1 ms clears them even without deletions. In the
second the main conclusion survives loss of any three series at the
primary settings. At the most permissive settings the whole-series
robustness test fails.

## A short certificate

At the primary setting in the second exchange, 19 pairs of observations
and 2,868 triples fail. Of the latter only 297 remain after removing
those containing a bad pair. Eight disjoint bad pairs and two more
disjoint triples force ten separate changes. The extra triples involve
A lines 2167/2168/2169 and 2185/2186/2187.

There is only one set of ten that hits every conflict. The table
locates its members in the original retagged CSV. Count the header as
line one and each row's first marked click as zero.

| A line | B line | Click indices on both tags |
| ---: | ---: | --- |
| 2166 | 2453 | 0 |
| 2168 | 2455 | 12, 13, 14 |
| 2169 | 2456 | 0 |
| 2180 | 2467 | 1, 2, 3, 4 |
| 2186 | 2473 | 0 |

This is a priority list for checking the sound. None of those ten is
necessarily erroneous. Paying for more changes can spare a member of the
list. With higher speed and acceleration budgets at 0.5 ms, only four
are forced at the new optimum. See [every comparison and disjoint
certificate](../../experiments/ray-curvature/results.txt). An optional
[common derivative check](../../experiments/ray-curvature/knots.txt)
gave no stronger exclusion.

## What survives

[#3379](https://github.com/DenisSergeevitch/whales2human/pull/3379)
constructs smooth trajectories with occasional path changes. Its
14-return example in the second exchange meets the range floor.
Here ten counts linked pairs departing from a fixed route, while
fourteen counts individual reflected arrivals in one construction.
[#3387](https://github.com/DenisSergeevitch/whales2human/pull/3387)
instead counts missing direct counterparts. These scores answer
different questions.

Both excerpts are from 31 March 2015 off Dominica, sw090a/b.
They reuse [S19A / DSWP](../../SOURCES.md#s19a-retagged-deployment)
and [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
and overlap S01. Removing that day leaves nothing to test. We assume
constant clock offsets, homogeneous sound speed and one stationary
point. A moving emitter, drift, range below the floor, a mistaken
link or errors larger than the tolerance could alter the result.
No number of callers or response is inferred. Independent ranging
and direct-path labels would test the assumptions. See the
[joining guide](joining-summary.md).
