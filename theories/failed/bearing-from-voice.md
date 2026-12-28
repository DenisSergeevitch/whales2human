# T-2936 · Holding the most recent delay beats extending a two-point track

**For 113 pulse-matched queries, extrapolation lands within .300 ms on 78 and holding the latest delay on 93.**

## Hide one delay at a time

For each qualifying Hawaiian coda we know the pulse spacing and hide the far-minus-near arrival delay. Find two earlier non-overlapping runs A and B close in spacing to the query, without consulting the query delay to rank them. Extend their straight line in time. Holding B fixed uses the same history. Both use the target's measured pulses, whose extraction already used array alignment. This is a masked table test on previously selected material, not fully independent acoustic tracking.

Of 371 clear runs, 174 have no eligible B and 84 have no A. The plan required extrapolation to improve the hit rate by at least five percentage points. On the remaining 113 queries the line loses by 13.3 points (69.0% vs 82.3%), so the primary test fails. Median absolute error rises from .108 to .182 ms and errors above 1 ms rise from five to twelve. July 19 supplies 80 queries. Omitting that field gives 25/33 versus 28/33. No single field omission reverses the loss. Dropping turning and loose rows gives 53/76 versus 66/76. Doubling the pulse radius to .100 ms gives 84/133 versus 103/133 and three extrapolations outside the physical bound, retained as planned.

## A narrower use for a line

For the 75 queries also bracketed by a future C, interpolation between B and C hits 69 times (92.0%) versus 62 (82.7%) for B alone. Median errors are .0997 and .1050 ms. All seven net extra hits are in the 47 cases where B is older than five seconds. Even there the median error slightly worsens (.115 vs .107 ms). This secondary subset requires later data and cannot establish a forecasting advantage.

For the July 19 overlap, row 803 has A=799, B=801 and C=805. Absolute errors are .182, .037 and .115 ms for extension, hold and interpolation. Row 804 lacks even a B. A poor or absent link cannot decide which animal produced the second run. Same projected delay is compatible with multiple directions around the array axis. Motion of the ship and of the source both affect it.

## Scope and checks

A separate implementation using exact fractions reproduced the hit counts, age split and sensitivity results. The test rows share references.

Evaluate bracketed gaps on synchronized independent tracks with known emitter and vessel motion.

[S08](../../SOURCES.md#s08-hawaiian-array) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2936](https://github.com/DenisSergeevitch/whales2human/pull/2936). [Plan](../../experiments/bearing-from-voice/plan.md) · [Replay and credits](../../experiments/bearing-from-voice/README.md) · [All counts](../../experiments/bearing-from-voice/result.txt).
