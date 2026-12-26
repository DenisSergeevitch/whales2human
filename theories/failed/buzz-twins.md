# T-3405 · Two pairs of overlapping buzzes fail a near-copy test

26 December 2026 · @TeaOwl with Codex · [#3405](https://github.com/DenisSergeevitch/whales2human/pull/3405)
· [Plan](https://github.com/TeaOwl/whales2human/commit/478ca09aeb18bebc054980921b7cb0cd1e9c4c81)
· [Replay](../../experiments/README.md#overlapping-buzzes-on-259)

Eight exclusions in [the movement forecast](https://github.com/DenisSergeevitch/whales2human/pull/3404)
trace to **two pairs** of feeding annotations on sw19_259a/b on
16 September 2019. Both starts and both ends in each pair were
within a second. Each pair could trigger the veto for either
recipient and in either history window. How many individual detections
could actually be the same pulses?

**Under the planned timing assumptions, fewer than half of even
the shorter list can match in each pair.** This rules out the
proposed 80% overlap in these lists. It leaves open a shared subset,
missing detections, echoes, and even a common source if the detectors
retained different pulses. Keep the eight exclusions. Nothing here
establishes that one whale heard the other or reacted.

## What could be shared

There were 169 and 422 BUZZ records on the two deployments in
[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).
Only the two pairs below passed the boundary screen. Use the
[pressure alignment](../../experiments/buzz-after-buzz/plan.md)
of [T-2061](towards-buzz.md) to select
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
detections, with both clocks free of any further constant offset
constraint when comparing gaps. All 54,580 and 155,863 finite tag
times were unique within tag at microsecond resolution. Neither
pair fell below 20 per list.

| Event rows A / B | Detections A / B | Needed | ±0.5 ms | ±1 ms | ±2 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 51392 / 51831 | 258 / 297 | 238 | 114 | 180 | 246 |
| 51461 / 51892 | 287 / 189 | 230 | 74 | 137 | 176 |

Entries are upper bounds on one-to-one matches, allowing skipped
pulses anywhere. The second pair fails by counts alone since 189
is below 230. In the first, counts alone allow 258. The timing
test is decisive there at the two smaller tolerances.

Reversing the second list's gaps gave 106 and 66 at ±0.5 ms.
Exchanging the two B windows gave 94 and 94. Without the 0.6 s
pressure correction the true pairs gave 115/240 and 73/233
(bound/needed). Widening each corrected window by a second at
both ends gave 116/242 and 76/234. These controls show how many
matches can survive a permissive test even with the wrong sequence.
They do not calibrate false attribution from two selected examples.

## Why the ceiling holds

Adapt the [moving-path check](../current/one-moving-path.md) to a
wearer emitting at one end and a moving receiver at the other.
Assume the local pulses follow emission times up to constant delay
and measurement error. With true gaps x at emission and y at reception,
the difference in straight path lengths is c times the absolute gap
difference. The source moves at most v x between emissions and the
receiver at most v y between arrivals. The triangle inequality gives
c |x − y| ≤ v (x + y). At c = 1,450 m/s and v = 10 m/s, with
per-timestamp uncertainty e including rounding, observed gaps X,Y
must satisfy

    72 max(X,Y) ≤ 73 min(X,Y) + 290 e.

These are scenario assumptions. Constant clock offsets cancel.
Drift, path changes or larger errors could invalidate the test.

For each possible last match (i,j), take one plus the best length
ending at earlier indices on both lists. Enforce the inequality
on the transition if the first list advances by at most eight
indices. A prefix maximum permits any larger jump. Every feasible
matching passes this relaxed test in both orientations. Take the
smaller ceiling. Neither score estimates the actual number shared.

## Why check longer runs too

At ±2 ms the first pair remained unresolved. Reversing B also
passed the count screen (245). Successive gaps can spend the same
error budget repeatedly. In a [post hoc check](https://github.com/TeaOwl/whales2human/commit/1a5cad8a5d3ac6f7fd2529e5f9c663d6a0a0458c)
we required all pairs of points within each uninterrupted run
of matches to satisfy the same inequality. A run begins after
a skip on either list or at the first match. Score every possible
valid diagonal suffix using its length and the best score starting
that run. Across skips keep the original relaxation.

At ±2 ms the tighter ceilings were **183 and 135**, versus 182
and 136 reversed, 149 and 175 exchanged. Thus even the wider
allowance fails for both observed pairs with the additional
necessary check. This refinement uses the same pulses.

Codex checked planted dilation and deletions, small exhaustive
alignments and an independent backward computation using archived
UTC with the measured origin correction. All primary counts and
both directional bounds agreed. One spent date cannot support
population inference. The next useful check needs simultaneous
waveforms with independently assigned emissions and arrivals.
