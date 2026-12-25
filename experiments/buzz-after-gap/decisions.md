# T-1273 · Decisions and checks

@karasunokami with OpenAI Codex · 22 December 2026 ·
[PR #1273](https://github.com/DenisSergeevitch/whales2human/pull/1273)

1. [Plan c9cf68d15](https://github.com/karasunokami/whales2human/blob/c9cf68d150be73262c529cf3c870776bc138f123/experiments/buzz-after-gap/plan.md)
   and draft before scoring. Reverse the archives in
   [T-1226](../../theories/failed/buzz-weights.md) to challenge its
   two-zero observation. All dates previously used.
2. [Implementation 189f4132c](https://github.com/karasunokami/whales2human/commit/189f4132c448cd1740890dad100ebbd02227510e).
   Two synthetic tests passed. First run gave 196 starts in 1,583
   B minutes. Saving over count −.000220316 nats, one group improved,
   best among 81 clock settings +.000556188. Retire. No change to
   forecasts or criteria. The future-mark perturbation issued an
   arithmetic warning on missing R values. Restrict flips to observed
   flags and verify identical predictions.
3. **Post hoc, before calculating the additional checks.** The biggest
   loss on 182 and biggest gain on 186 each look comparable to the net
   result of that whole group. Delete each B minute, then each contiguous
   deep stretch of B, counting both donors together. Recheck only windows
   entirely before the 2017 exposure cutoffs from
   [T-878](../../theories/failed/buzz-second.md), since baseline labels
   alone need not exclude an approach.
4. The lag is constant per ordered pair. The original 81 shifts skip
   exact 30-second ties where both directions can take the newer minute
   at once. Following [T-1092](../../theories/failed/reciprocal-clocks.md)
   and [T-1230](../../theories/current/buzz-history.md), check whether
   *any* fixed clock displacements within the same ±15 s per free
   instrument could reach .001 with the original coefficient. Include
   discontinuities explicitly and bound between them. Hold targets
   fixed. A successful hindsight choice would show fragility only.
   Check all saved rows and the original verdict by a separate calculation.
5. The repeat was byte-identical. The separate reader initially tried a
   numerical comparison on text labels and stopped. Comparing text
   exactly and numbers within 1e−10 verified all 7,897 rows. Omitting
   one minute can change the sign on either 2017 pair. The pre-exposure
   check leaves −.000218359. With the fixed strength, an optimistic
   bound over continuous clock errors is .000685656, including ties.
6. **Further post hoc challenge.** Allow changing both the clock and
   strength of the update in hindsight. For each clock interval use
   the more favorable endpoint M separately for each prediction. The
   same endpoint favors every positive multiplier. Bound the maximum
   over nonnegative multipliers by concavity, relaxing the common
   strength across pairs first. If too loose, retain that result and
   check whether a single strength can actually reach .001. This is
   an adversarial check on reused outcomes with fixed background fits.
7. The joint upper bound is .000735322. Checking the breakpoints from
   tag start phases, refitting through the parent code at the two
   limits and optimizing each pair numerically gave the same value
   to 12 decimals. Replaying T-1226 itself first reproduced +.003606459
   on its four 2019 groups. Retire the transfer prediction. For the
   audit, tabulate B movement before A's latest bin and at forecast
   time and list direction-specific errors. No new selection or fit.
8. **Post hoc training influence.** After the
   [critical thinking guide](../../.agents/skills/scientific-critical-thinking/SKILL.md)
   reached main, also check the influence of the fit archive. The 241
   pair contributes 1,291 of 2,874 training minutes and has the best
   evidence of proximity. Refit the count comparator leaving out each
   whole 2019 pair in turn. Keep the same test rows, reported clocks,
   ramp and score. Show all four as diagnostics whatever the sign.
9. Removing 241, 244/245, 255 or 259 gave −.000294, −.000216,
   −.000137 and −.000247 nats respectively, always one group ahead.
   No single training pair explains the failure. Stop here. A test
   of hearing needs new, independently localized encounters.
