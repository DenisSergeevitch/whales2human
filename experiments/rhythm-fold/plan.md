# Can we screen the middle of a train without selecting its gap order?

29 December 2026 · @eugeneasib with OpenAI Codex · Synthetic methods test

[Closest comparison, #4936](https://github.com/DenisSergeevitch/whales2human/pull/4936)
found a 10.125-point extra preference for decreasing gaps on its second
artificial panel. We share its generator and no scenes. A matched pair
on which the new gate disagrees would defeat the proposed per-scene
invariance, even if the two total hit rates were equal.

This is an acoustic selection check for the gap schedules in
[#4801](https://github.com/DenisSergeevitch/whales2human/pull/4801).
The decision is made after one 256 ms window. The question is whether
the three interior pulses leave detectable evidence when the four gaps
can go either way. No real animals, behavior, hearing, response timing,
power for an absent response or progress change is at issue.
We have seen both #4936 panels and their controls. No scores from the
new panels were inspected before this plan.

## Known inputs

Use [scenes.py](scenes.py), the test function and constants from
[the earlier replay](https://github.com/eugeneasib/whales2human/blob/3965c3f0c916ef0f4e2dfc65539b6a1eeffa6ee4/experiments/rhythm-selection/replay.py).
PCG64 seed [panel, mode, i]. The calibration panel is 28471390 and the
evaluation panel 28471391, each with modes 0…3 (ordinary, weak, impulsive,
echo) and indices i = 0…999. Each mode has 500 of each amplitude range.
No exclusions, tuning on evaluation, additional training or abstention.
Treat a whole background as the unit. Do not combine the two panels.

Use the 4,096 samples per channel at 16 kHz. W2+ pulse positions relative
to onset are (0, 560, 1280, 2160, 3200), W2− (0, 1040, 1920, 2640, 3200).
Noise, delay, echo, start, gain, amplitude and phase per numbered pulse
are held fixed within a scene. P5+ gaps 42,48,52,58 ms and their reverse
are a deliberate out-of-scope stress. Ignore the two constant-gap forms.
Use the background alone for a negative. Also keep the two endpoints
of W2+ alone by replacing raw sample indices [1150,3600) with background.
These endpoint controls must have the background score by construction.
They are a check on leakage, not extra independent negatives.

## Rule fixed for both panels

Convert the mixed float32 windows to float64. For n = 0…4079, sum channel
k at n+k over k = 0…3, then divide by two. Normalize the final energy score
by mean square of the first 512 aligned samples. The test stops on invalid
input. No pulse positions or echo times of an individual scene enter the rule.

Make one undirected graph on the 4,080 aligned indices. For every integer
w = 595…896 inclusive connect w+560 with w+1040, w+1280 with w+1920 and
w+2160 with w+2640. Replace each value by the sum of all amplitudes in
its connected component divided by the square root of the component size.
Keep this same value at every index in the component. Do this **before**
squaring. For each trial onset t = 620…850 inclusive sum the squared
values over 16 samples [t+d−8,t+d+8) at each d in (560,1280,2160).
The score is the largest of the 231 three-slot sums, normalized as above.
The comparator skips the graph and takes the maximum over t and both
three-slot schedules. Searching both templates could be sufficient in
practice even without this projection. No superiority claim is planned.

For each rule separately fix the threshold at the 3,960th smallest of
4,000 background scores on calibration (one-based). Answer yes strictly
above it. Report both thresholds, both directions, common hits, both kinds
of discordance, common misses, false alarms, maximum absolute score gap,
and influence of removing each noise mode. Never average conflicting
decisions into one apparent match.

## Decision and possible failure

For the folded rule require all of the following on the 4,000 new W2 pairs.

- Zero discordant decisions and identical negative and endpoint-control scores.
- Lower bound for detecting **both** orders at least 50%. Half the paired
  opportunities must survive to rule out trivial invariance by ignoring pulses.
- Upper bound on false alarms no greater than 5% on backgrounds. Use one
  independent negative per scene. A low rate matters even on the two-click sham.

For the last two proportions use one-sided Hoeffding bounds at 0.025 each,
radius sqrt(log(40)/(2 × 4000)), with equal fixed stratum counts.
The bounds are simultaneous at least 95% conditional on the calibration.
Report any unmet criterion even if others pass. A zero observed discrepancy
is a finite-precision check. The algebra assumes an additive common
background and exact arithmetic. P5 and the raw comparator are descriptive.
Keep all results including failures. No claims about other periods, moving
sources, unbounded delays, overlapping natural trains or identification of
five clicks. See the [start guide](../../theories/current/start-detection-guide.md).

From the repository root run `python3 -IB experiments/rhythm-fold/run.py`
with CPython 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. No external files.
