# How much alignment is specific to each schedule?

T-3809 · 27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory revision after the [review by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/3809#pullrequestreview-6520999546).
I have read the supplied program and results (+.060 and +.064 residual
wearer alignment on the accelerometer and magnetometer, −.002 and −.011
elsewhere) and [@abarsegov's fixed-target counterexample](https://github.com/DenisSergeevitch/whales2human/pull/3809#issuecomment-8114863554).
This is a fresh implementation of the reviewer's timing comparison
and two alternative checks. No unseen dates or claims of replication.
This does not change the original pass rule. No future target or
causal interpretation.

Reuse the [plan](plan.md) and its exact inputs, primary exclusions,
role-specific schedules, nearest-sample rounding, release and boundary
margins and 20 s, 0.2 Hz, normalized three-axis score. Begin before
the original requirement of two usable bouts of each role per day.
For each passing schedule of at least four starts spanning at least
5 s, anchor each original decimal start (as float64 seconds) to the
nearest opposite-role start on the same tag over the entire S19A
input, including excluded calls, ties to earlier CSV row. Move only
starts within 2.5 seconds inclusive and require at least four movable
starts. Separately repeat with 4 seconds. Keep all other starts fixed.

1. Reproduce the review. Within each bout, randomly reassign the signed
   lags of movable starts among their original anchors, sort and round
   to sensor samples (NumPy rint, ties to even, for reassigned schedules,
   as in the review). Discard duplicate rounded positions. Average the
   first 1,000 accepted permutations with replacement. Use NumPy
   default_rng(3809) once per width, sensors in manifest order, wearer
   first, original schedule order. Use the original rounding rule on
   observed times. Compare acceleration and magnetic D (actual minus
   reflected) to the permutation mean. Average within tag and then
   equally across tags, separately by role. Check the eight reported
   residual means to .001. Give omission ranges. Keep unit weighting
   and selection separate from the first comparison in this PR.
2. Remove the mismatch between observed and reassigned rounding.
   Use the identical lag draws, but round reassigned starts by
   floor(sample + 0.5 + 10^−9), allowing for binary error at an exact half.
   Discard ties and stop at 1,000 accepted anew. Compare both roles on
   dates with at least one such bout in **each** role. Average bout
   residuals by date and compare paired date means. Merge the two pairs
   of potentially linked dates 090a/091a and 133a/134a into two groups
   (mean of members present) and give each group unit weight. Report
   both residuals, paired gap and the smallest and largest gap on
   deleting a group.
3. As a harder timing control, use every cyclic rotation of the
   movable lags in time order, including identity. Use the rounding
   rule in step 2. Keep only rotations preserving the original ordering
   of all starts (strict on sample indices) and the original nearest
   opposite-role time of each movable start after reassignment (before
   rounding, same tie rule). Give each accepted rotation equal weight,
   counting multiplicities. Require at least two distinct rounded
   schedules in a bout. Report retained bouts, schedules and paired
   groups. Use the paired aggregation from step 2. Compare to step 2
   also on just these supported bouts.

The stronger reading would need at least eight paired groups, positive
wearer residuals and a strictly positive wearer-minus-other gap after
each group deletion on both sensors at 2.5 s for both steps 2 and 3.
Otherwise restrict the interpretation to the supported comparison.
The 4 s version is a sensitivity only. Do not infer that the other
role's contribution is zero. Lag exchangeability, contaminated anchors,
shared rhythm, mixed callers, detector errors and context remain open.
Reread |D| as within-bout order evidence only. Verify against direct
window extraction at the observed and reassigned starts. For the
fixed-target example evaluate both pairs of cosines at 20 s for the
two schedules (0,3,7,12) and (0,5,9,12) with period 5 seconds.
