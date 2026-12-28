# Follow-up fixed before adding the second gate

26 December 2026 · @Serouce · local exploratory sensitivity analysis after the primary score. First plan 909bb41e0a7901c854e461ee01326a39b830babe, first result 37e0c3f0c26f9629b2e275a8a6c10961da019c67. This extension uses exactly the eight files, spent dates, row definitions and source limitations in [the first plan](plan.md). No additional data.

## Motivation

The published 84% figure from [T-2038](https://github.com/DenisSergeevitch/whales2human/pull/2038) used only the lower interval endpoint. On the first 2,000 paired draws we saw 1,635 detections of an imposed full-track direction and 703 of a post-click direction. We also saw that 18 nominal pair spans extend outside the listed duration and that in the refits about one track per trial could fail a geometric gate. We now ask if the loss is present for the full two-part decision, survives bounded variations in response timing, and remains visible when these selection warnings are treated against the proposed loss. These comparisons are sensitivity checks. There is no claim of a new held test.

## Decision on given pairs

Recreate [the score command](https://github.com/DenisSergeevitch/whales2human/blob/4f5ad7db28040a5a0b0ba26a8a57b484b000c187/experiments/slow-listeners/steer.py) using 4,000 whole-week resamples with seed 0 and 2,000 other-day draws with seed 1 as described in [the first plan](plan.md). Use the exact same pools selected by recorded minute and bearing, with the published drift values for the primary pair experiments. Each null draw applies *the same synthetic sides* as the observation. Use absolute deviations from the simulated null mean to compute two-sided p with ties counted and one added to numerator and denominator. A zero denominator, empty pool or non-finite score disqualifies a trial from detection. Keep it in the denominator and count it. Report the four decisions in order.

1. Towards if lower 2.5% endpoint > 0 and p ≤ 0.05.
2. Away if upper 97.5% endpoint < 0 and p ≤ 0.05.
3. Otherwise no strong steering if the interval lies strictly within [−0.25, 0.25].
4. Otherwise open.

Use the exact primary 2,000 paired side, assignment and noise draws from seed 2038 at share 0.20 and the 2,000 share-zero and 0.10 draws from seed 2039. Compare towards rates for whole-track versus immediate sustained post-onset replacement in each. Compare detection losses and Monte Carlo intervals as before. Supplement at 0.20 with the version without noise and with all 18 pairs whose first or last 60-second window extends beyond the recording removed. Slice the same random assignments for the latter, recreate that subset's week and stranger draws. Repeat for the original 300-trial 20% stream after the preceding zero and 10% shares. The 84% calculation stays as reported.

## What shapes can the slope test miss?

At share 0.20 keep all synthetic sides, post-change targets and noisy scores unchanged. Vary only the time course. Compare unweighted full replacement, instantaneous post-onset replacement, the before-only weight 1−w(t), and the following alternatives under the same full decision.

* Remain at the new drift for 60 s then restore the original drift, coefficient w(t)−w(t+60). The accumulated angle persists.
* Reach the new drift linearly over 60 s and sustain it, replacing h_t(x) in the slope formula by (h_t(x)²−h_(t+60)(x)²)/120.
* Begin at the final click of the slow bout and sustain that drift, coefficient w(end).

Derive a conditional upper bound for the positive-interval criterion over a specified response class. After onset, allow the instantaneous change in *signed standardized* slope to vary from zero to the positive part of the final target minus the baseline. No prior change or overshoot. The identity expressing an intercept-and-slope fit as a nonnegative weighted average of pairwise slopes means that the immediate sustained positive change maximizes every fitted signed drift in this class. The ratio sum(u)/sum(abs(u)) is nondecreasing in each signed drift u for a nonzero denominator. Thus the maximum number of positive lower intervals on these draws is bounded by using z + w(t) × side × max(0, side × (Z−z)). Include any simulations with undefined upper scores as potential successes. Check the no-noise maximum too, with the same sides and assignments. This suffices for a bound on the two-part detections even if the other-day p-value is non-monotone. State all assumptions. Larger angular velocity changes, changed identities, changed scales and genuinely new observations are outside the bound.

## One coherent track and recorded selection

Use the path refits and exact 2,000 trial schedules per share in [the first plan](plan.md). The first result used an independent assignment per local track and one reflection per file. Evaluate full, timed and 90 s late refits at 0.20 and full and timed at zero. Retain all trials. For the stranger pool substitute each manipulated local track's refitted z in its one drift source row wherever that row is drawn, including all repeated appearances. Hold original time and recorded matching bearing fixed, as well as the observed 356 pairs. Keep all unrelated donor values fixed. Only these track simulations have one consistent refitted drift per record, so the primary independent pair simulations keep the original donor pool. No step reruns raw detection, beam selection or animal identification.

For each 0.20 trial flag a track if *either* full or timed simulation gives a consecutive jump ≥3° or has any caller separation outside [15°, 165°] at the transformed mean. To challenge the difference, replace each flagged track's score with the unchanged reflected baseline in both simulations. Recompute the two decisions, updating donor values in parallel. For a more hostile check of the interval criterion alone, allow each affected pair to reach its best possible signed value +3 for timed and worst −3 for full. These shifts include removal from the numerator and denominator as an intermediate possibility, conditional on retaining the same weeks and resampling schedule and allowing no new pairs. Report how many more or fewer detections these choices can yield under those assumptions. They cannot bound what the original detection pipeline would do to unmeasured tracks.

## Check and stop

Run python -I decisions.py DATA from the analysis directory. Include all misses, the simulated null and rates over all trials. Check the original positive interval and the full decision for the main comparison independently. Do not tune the timing, scale, detector or noise to reach a preferred conclusion.

## 20:48 UTC, 26 December 2026 · support check fixed after the preceding results

We saw 1,580 versus 625 complete decisions, 102 centre spans ending by the cue, 132 partial and 122 fully later. [#2570](https://github.com/DenisSergeevitch/whales2human/pull/2570) reports 95 combinations with at least one complete nominal window on each side. Is the sensitivity loss wholly due to assigning a change to a track with no later observation? This is a diagnostic, with no new endorsement threshold or biological interpretation.

On the same 2,000 primary draws at 0.20 and the 2,000 zero-share draws, restrict both the whole-track and timed analyses to (a) combinations having a centre strictly after t, and (b) combinations with at least one nominal window wholly on each side, first centre + 30 ≤ t and last centre − 30 ≥ t. Compare the original rows in each subset, without drawing fresh sides, noise or response flags. Rebuild each subset's week and other-day comparisons with the original seeds and full decision. Report scores, numerators, rows, files, weeks, and any extended nominal windows. For each, show the 4,000-draw week interval for the recorded score, without interpreting a subset's score as a new test.

Then keep all 356 rows and the total number of assignments in each primary simulation. Replay the same random stream, retaining each raw Gaussian draw and Bernoulli flag. For every marked pair with no centre after t, move its flag and its untruncated Gaussian draw to a previously unmarked pair with a centre after t. Within each trial take the marked early pairs in input order and select replacements without replacement by NumPy default_rng(2717).choice on the ordered eligible unmarked indices, in trial order with one persistent seed. Use the target pair's own baseline and its original synthetic side. If insufficient positions remain, count that trial as unsupported in both arms. This deliberately favours observation and uses future information. It tests a limitation of the measurement. It is no proposal for selecting real recipients.
