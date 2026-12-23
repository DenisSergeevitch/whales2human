# After scoring: why did the fitted model improve on every date?

The support test failed. Only April 1 had mixed strata, with five
wins in nine comparisons. Yet adding the continuous ratio saved
.01787 Brier on average and helped on all four dates. Only one
ratio reached 1.5. Check whether the exact value at each opening
matters beyond the calling fragment and each animal's turn history.

1. Replace B's measurement with A's. Compare gains with 999 refits
rotating the B ratio cyclically within recording pair and direction,
including identity uniformly per block (NumPy seed 663). Preserve
each block's distribution and temporal pattern up to wrapping.
2. Replace each B ratio with its recording-direction mean. This
uses future cues and is a retrospective control only. Compare a
constant forecast using the training prevalence and a simple turn
rule. Predict B when the last directed link in this recording pair
before A was B, otherwise A. Add both previous B and the presence
of any such previous link to the baseline and repeat the cue test.
3. Remove the lone ratio at least 1.5 and refit. Also remove each
recording pair in turn and refit the frozen comparison. Report
extremes. None of these checks changes the original coverage rule.
