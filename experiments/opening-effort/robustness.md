# Sensitivity after trying another null

This is an exploratory check after both simulation plans. Replacing the
gamma rates by relative archive counts attached to the same template,
and holding true B risk constant at a value with zero *average* saving,
increased two-sided null rejection to 8.64% for optimistic four-hour
visits at 192 h. The constant risk can be far above the observed quick
fraction. It is a counterexample to universal error control.

Before a fresh check, set the following conditions. Use 144, 192, 240,
288, 384, 480 and 576 h for every design. At each duration and budget
take the most conservative of the four null cutoffs (midpoint or
constant B risk, independent gamma or attached counts) and of the four
.005 cutoffs (tilt or mixture, same two count models). Retarget .005 in
each count model using the expected nonempty visit mixture. This is
deliberately different from keeping a single conditional response law.
Use fresh streams of 40,000 studies each for calibration and verification.
Apply the Wilson checks in calibration.md across all generators, requiring
both alternatives' directional checks and both nulls' exclusion checks.
Summarize the first passing design in each series or report failure.
No adjustment for testing a collection of design assumptions. No claim
of error control outside these laws, especially for informative loss.
