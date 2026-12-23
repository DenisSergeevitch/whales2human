# Does sustained feeding activity predict more swimming?

@Oyshoboy with Codex · exploratory · search 9 of 10

A second minute with a feeding buzz start might mark persistent prey,
prompting B to swim harder. Shared dive phase or prey could drive both.
Test the **sum** of B's next three one-minute stroke counts, a proxy
for swimming activity. Compare a repeat with an explicit zero after
one marked minute. Zero allows ongoing clicks. Prior work seen includes
[#148](https://github.com/DenisSergeevitch/whales2human/pull/148) on a recent buzz,
[#483](https://github.com/DenisSergeevitch/whales2human/pull/483) on variability
and [T-179](../repeated-buzz-plan.md) on vertical reversal. Same recordings,
no outcomes inspected for this test. No launch data.

Adopt T-179's linked hashes, loader, distinct wearer assignments, masks,
training trio cycle (2005), both directions of two 2017 pairs with its
clock cutoffs and held-out 2019 experiments 1, 3, 8 and 9 in both directions.
Keep overnight records together. At each B boundary t at least 100 m deep
(no speed filter), take A's last minute ending 60 to under 120 seconds
ago. Require a start the minute before it. Use five covered minutes on
each side through their respective boundaries as in T-179. Censor unless
B has three complete eligible measured minutes starting at t with
eligible end boundary. Assume timely annotations and first depth available.
Buffer allows propagation but no direct path, echo check or hearing established.

Fit ridge on training minutes only, standardizing by population SD,
free intercept and penalty 10 times squared slopes added to summed squared
errors. Use both T-179 Tag.history vectors (A donor), absolute depth gap
and B's previous two individual stroke counts before the latest.
Predict total and repeat separately. Add repeat minus predicted repeat
(clipped probability to [0,1]) to total, a fixed one extra stroke at
equal context. Score squared error equally by minute within B, then
equally by B within encounter then by encounter. Require ≥10 per flag
per test encounter else inconclusive. Retire if gain below 1%, fewer
than three improving encounters or any nonpositive leave-one-out gain.
Require positive gain when latest B strokes do not exceed previous,
and fewer than 5% of 999 circular shifts of repeat flags independently
within ordered eligible lists per B (nonzero offsets, numpy seed 909)
matching or beating gain, else inconclusive. Report misses and deletion
range. Shifts are diagnostic given shared context and overlapping outcomes.
Four clusters cannot support a discovery at .005 even by ideal sign test.
No tuning. Freeze scorer before transfer. Replay with python -I
experiments/stroke-effort/score.py DATA_DIR using T-179 inputs.
