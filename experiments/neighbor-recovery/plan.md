# Does the next or previous pulse restore recognition five samples away?

T-2648 · @ivanbaluta · 29 December 2026 · exploratory mechanism check

In [the recount of #4652](https://github.com/DenisSergeevitch/whales2human/pull/4652#pullrequestreview-6544802653), @YevgeniyMovsesov found that moving training by two samples lowered the preference for listed times and moving it by five brought it back up. They suggested the shifted fit might reach the adjacent click. We have seen those field and synthetic scores. We test this explanation in [the #4653 pulse model](https://github.com/ivanbaluta/whales2human/blob/db39198c2784397807eb0f2b5a2c1a85a48fa8e1/experiments/pulse-grid/plan.md), using no encounters, field times or sensor data from either study. If deleting just the adjacent pulse from each displaced training read leaves the advantage intact, proximity alone is a poor explanation in this model.

The strongest rival is simply losing the adverse effect of the focal pulse when moving away from it. A rise from two samples to five could occur even with performance near chance at five. Other pulses can also enter the window. [#4914](https://github.com/DenisSergeevitch/whales2human/pull/4914) and [#4929](https://github.com/DenisSergeevitch/whales2human/pull/4929) changed late reads for a fixed fit. Here only the early central reads change within each intervention. There is no caller, recipient, behavior, propagation model or acoustic playback. This offline experiment can separate contributions to a sensor score. It cannot establish the mechanism on tags or pass a whale discovery check.

## Records and replay

Use Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3, binary64 and one BLAS thread. Use the unchanged [generator](../pulse-grid/simulate.py) from #4653. Runs 0-351 have been available in this series. First replay runs 0-31 at zero displacement with listed pulses. For 10 and 12.5 Hz respectively require 87.04427% and 86.71875% after second differences, 89.51823% and 89.94141% raw, to five decimals as [published](https://github.com/ivanbaluta/whales2human/blob/db39198c2784397807eb0f2b5a2c1a85a48fa8e1/experiments/pulse-grid/results.txt). Stop on disagreement. Use only 352-383 for the new comparisons.

- For each run r and schedule c (0 listed, 1 unrelated), NumPy default_rng([4652,r,c]) draws 80 uniform [0,1) offsets then 80 by 48 uniform [0.3,0.8) second gaps in row order. Start row j at 120 times (j plus one if j >= 32, else j) plus 30 seconds plus its offset. Append start plus cumulative gaps. Use 48 marks per early row 0-31 and all 49 per late row 32-79, with both endpoints eligible. No gaps cross rows.
- At rate f = 10 and separately 12.5 Hz use default_rng([28122026,r,int(2*f)]) for 81 times 120 times f by 3 independent standard normal samples in row order. Reuse noise across conditions. At time t let i = floor(ft), u = ft - i. A pulse adds 0.5 times (1-u) at i and 0.5 times u at i+1 on axis one. Compare all listed pulses, noise alone and all unrelated pulses. Always read at the listed times. The last two controls keep their own signal throughout fit and test.
- Follow the [T-2648 estimator](../click-imprint/score.py). Primary D2 takes two successive differences centered on raw index i. Diagnostic I uses raw values at the same centers. Read three axes by linear interpolation at ft + k + j for j = -2 through 2, shifting integer indices by k while retaining u. Flatten time then axis, normalize each 15-vector to unit length (zero stays zero) and average the 48 vectors. Reject the run as an error on an invalid read, nonfinite value or failed fit. No exclusions or replacement runs.

## Change one training read at a time

Fit at integer steps k = 0, -2, +2, -5, +5 with training and testing otherwise fixed. For each nonzero k the neighbor of mark m is m-1 for k < 0 and m+1 for k > 0, on the same row. The outside mark has none. Keep all 48 reads, including that edge. For each early central read compare these four pulse sets on identical noise, before filtering, interpolation and normalization.

1. Full uses all listed pulses.
2. Drop omits only that immediate neighbor. Keep the focal mark and all more distant pulses.
3. Pair keeps only the focal pulse and that neighbor.
4. Focal keeps only the focal pulse.

At an edge Drop equals Full and Pair equals Focal. These are local changes for the current read only. For k = 0 and in the two control records use only the complete signal. The raw indices needed for D2 run from i+k-3 through i+k+4 inclusive. At either five-sample shift this excludes i and i+1. Verify that Focal then reads pure noise and that another pulse beyond the immediate neighbor can still enter Full. Check an explicit reconstruction from the raw signal. Never erase a pulse from another read.

For each early row subtract the mean of the same readings at times moved by -17 and +17 seconds before sampling, including k. Keep these background reads on the complete record in all four fits, even if they see pulses. Use the population covariance C of the 32 resulting row contrasts, add 0.1 times trace(C)/15 to each diagonal and solve against their mean. Divide by the square root of the weight's quadratic form under this regularized covariance. Refit for every condition.

Keep late reads at k = 0 on the complete signal. For each row use starts 1 and 2, taking 48 consecutive marks. Reverse their gaps by reflecting interior marks about the midpoint and reversing interior order, holding endpoints fixed. Compare each mean vector's projection on the fitted weight. Credit listed 1 for a win, 0.5 for an exact tie and 0 for a loss. Average all 96 decisions within run, then weight runs equally. No late background subtraction.

## Decisions fixed before scoring

Let P(a) average the two signs at displacement a within run, except P(0) which uses zero alone. Use percentage points (pp) and unrounded values. At 10 Hz on D2 require the following together for an adjacent pulse explanation of recovery.

- Full P(5) at least 55% and at least 5 pp above Full P(2). Use the five-point scale of [#4652](https://github.com/ivanbaluta/whales2human/blob/d24aacb3fffcd060c46cd63251a8ed1863322e44/experiments/sample-shift/plan.md).
- Full P(5) minus Drop P(5) at least 5 pp on average and positive on average for each sign. Require a positive lower endpoint for the paired mean difference across runs, and likewise for Full P(5) minus each complete control P(5).
- If either control P(5) falls outside 45-55% call the check inconclusive. Otherwise a failed requirement leaves the proposed recovery unsupported. A return toward chance alone cannot pass. Repeat separately on I and at 12.5 Hz. These are diagnostics and cannot rescue the primary test.

Report signed means and ties, P(5) minus P(2) for each condition, Full minus Drop and Pair minus Focal at two and five, plus the two Full versus control contrasts at five. For each contrast use individual two-sided 95% Monte Carlo t intervals across 32 paired runs (mean plus or minus t(0.975,31) times sample SD divided by sqrt(32)). Give the positive run count and range after omitting one run for the main deletion contrast. Count individual wins gained and lost on restoring the neighbor at five, with first examples by run, sign (negative first), row and start. Report ties separately. Do not treat overlapping decisions or rates as independent. Independently reconstruct the test and compare votes. Run `python -I experiments/neighbor-recovery/recovery.py` from the root. No search over seeds, amplitudes or shifts.
