# Can smooth receiver motion still fit one stationary source?

T-3379 · [#3379](https://github.com/DenisSergeevitch/whales2human/pull/3379)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory

**Yes, if a tag can mark an echo instead of the direct arrival.**
Each conversation separately admits one stationary emitter and two
receivers with continuous velocity and acceleration. Every selected
pair fits. Keeping the ray type fixed at each receiver fails in
both conversations, even with twice the speed budget.

[Plan](../../experiments/smooth-source/plan.md) ·
[Replay, data and credit](../../experiments/smooth-source/README.md) ·
[All bounds](../../experiments/smooth-source/results.txt) ·
[Independent arithmetic](../../experiments/smooth-source/audit.txt)

## What makes the difference?

In the second exchange, take the first click on A line 2181 and the
third on 2180. Their marks are 18.1167 ms apart on A and 22.5504 ms
apart on B (lines 2468 and 2467). That is a **4.4337 ms discrepancy**.
At 1,500 m/s, allowing 0.5 ms of error on each of four timestamps
and 10 m/s motion on each tag can account for at most 2.28445 ms
if each receiver uses the same path type throughout. This bound
works for a stationary source or its stationary image. In the example
below, A marks a surface reflection for the click on 2181 and a direct
arrival for the click on 2180.

The [previous construction](https://github.com/DenisSergeevitch/whales2human/pull/3371)
allowed velocity jumps of nearly 20 m/s. Here both receiver tracks
are cubic splines, constrained through every interval. The source
has fixed depth. Its direct distance uses the difference of source
and tag depths. Its distance via the flat surface uses their sum.
Both use the very same receiver position at actual arrival.

## Examples under 5 m/s and 2 m/s²

| Check | First exchange | Second exchange |
| --- | ---: | ---: |
| Unique linked series | 34 | 42 |
| A / B marks in those series | 173 / 174 | 282 / 283 |
| Unique elapsed matches before neighbour screen | 160 | 238 |
| Matched pairs fitted after screen | 156 / 156 | 226 / 226 |
| Pressure samples per tag | 1,383 | 1,147 |
| Surface reflections on A / B | 0 / 3 | 8 / 7 |
| Source depth, m | 25 | 840 |
| Slant distances, m | 990.497–1,012.661 | 1,177.913–1,201.454 |
| Speed upper bound, m/s | 1.642 | 2.069 |
| Acceleration upper bound, m/s² | 0.454 | 1.991 |
| Largest pressure depth correction, m, upper bound | 0.205 | 0.212 |
| Largest timing correction, ms, upper bound | 0.474 | 0.488 |
| Shortest emission gap, ms | 31.34723 | 11.35948 |
| Subtracted B clock offset, ms | −1,449,766.4 | −1,449,674.0074 |
| Fixed-ray contradictions at 5 m/s | 3 / 12,090 | 19 / 25,425 |
| Fixed-ray contradictions at 10 m/s | 3 / 12,090 | 9 / 25,425 |

Both fits also pass at 10 m/s and 10 m/s² using the same 500 ms
grid and the same controls. The denominator for the fixed-ray
comparison counts unordered pairs of retained pairs. Several
contradictions can involve the same click. The largest excess in
the first exchange at 5 m/s is 1.571842 ms on A lines 2100 and
2101. In the second it is 2.291476 ms on 2180 and 2181.

A post hoc search found a second fit with **14** reflections in
the second exchange (8 on A, 6 on B). It changes the ray on B
line 2456 at zero-based ordinal 7 and refits both trajectories.
This costs more depth adjustment (up to 0.438 m) and gives a
shortest gap of 11.45359 ms. These counts are upper bounds on
the number of returns sufficient for these fits. There is no
optimality claim. The [planned lower-bound test](https://github.com/DenisSergeevitch/whales2human/pull/3389)
asks which exceptions are unavoidable.

## What could rule this out?

The models allow missing paths, rapid emissions, arbitrary fixed
tag bearings and separate clock offsets and geometry per exchange.
There is no signal-strength model. The illustrative motion limits
have no biological calibration here. The earlier fits in #3371
held pressure much closer to its stored values. Here we used
the planned 1 m allowance. All estimates are conditional on the
selected correspondences.

These are two excerpts from **one previously studied date**,
31 March 2015 off Dominica, sw090a/b. The [S19A](../../SOURCES.md#s19a-retagged-deployment)
table overlaps S01. The [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
links and [S06](../../SOURCES.md#s06-depth-and-posture) pressures
add no independent encounter. Removing that day leaves no test.
The exact checks bound numerical uncertainty. They cannot assign a
probability to one caller or tell how many animals participated.

To challenge the construction, independently localize the direct
arrivals on the contradictory pairs, measure the clock drift and
tag separation, or constrain the missing direct paths on continuous
audio. See the [coverage test](https://github.com/DenisSergeevitch/whales2human/pull/3387)
and [joint-start guide](joining-summary.md). No listener response
or translation follows from these fits.
