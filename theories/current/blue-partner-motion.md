# Blue whale partner motion

Does the preceding posture change of TDR15 predict the first marked lunge of TDR14 in 10 to 20 seconds, beyond own motion and shared dive phase?

On 3,272 nominal matched ticks with 84 targets, aligned Brier loss was 0.013421 versus 0.015413 for the baseline and 0.014531 for the phase matched decoy. On the 2,811 ticks shared across clock shifts, with 38 targets, nominal aligned loss was 0.008189 versus 0.007504 for the decoy. The registered robustness criterion failed. The pressure comparison had zero targets on 1,820 matched ticks.

The [post hoc support check](../../experiments/recheck-blue-partner-motion-vs-local-phase-decoy/README.md#post-hoc-separation-of-window-selection-and-clock-shifts) found that requiring a match at all offsets removed 461 nominal ticks and 46 of the 84 targets. On windows common to zero and each shift separately, gain over the decoy rose at negative shifts and fell at positive shifts.

One previously studied dyad cannot establish perception or generality. Clock alignment, true lunge onset and shared prey changes remain unresolved. Independently synchronized tags with onset marks and prey measurements could test the forecast again.

[Plan](../../experiments/recheck-blue-partner-motion-vs-local-phase-decoy/plan.md) · [Analysis](../../experiments/recheck-blue-partner-motion-vs-local-phase-decoy/README.md) · [PR #3965](https://github.com/DenisSergeevitch/whales2human/pull/3965) · @SeiOkami with Codex
