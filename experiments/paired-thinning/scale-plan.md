# Does the small finite gain extend to other B blocks?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up after [the primary analysis](screen-plan.md). The 42 exact
population gains were positive but averaged only 1.416 × 10⁻⁶ and
never reached 0.008% of the general upper bound. These are gains for
known finite populations. They give no guarantee when conditional means
must be estimated using other blocks. Do not revise the primary result.

1. For the main four-bit summary also report the scale relative to
   the mean squared error using H alone on these same panels. Average
   each error across panels first. Report the range of individual
   relative gains where the denominator is positive.
2. Keep the original pools, cutoffs, cues, histograms and weights on
   selected combinations. Split the 64 B blocks into first vs last 32
   in time order and swap once. This is a fixed design comparison,
   not a chronological forecast. For each panel estimate the two
   conditional means from the training B blocks and all A assignments.
   Fall back from an absent H,X cell to the training mean at H, then
   from absent H to the overall training mean. Do not tune, smooth or
   discard observations. Use all selected held combinations, pooling
   both swaps before averaging panel errors. Report gains on the raw
   scale and relative to average baseline error. Count the number of
   panels improving and the number of assignments without a supported
   H or H,X cell. Compare against fitting no X. Repeat for constant H.
3. Use unchanged estimators for a check alternating odd and even B
   blocks instead of contiguous halves, then for both splits of B
   after also splitting A in the same manner. In that last check
   keep only assignments with both roles in the same half. Never train
   on either member of a held pair. All medians come from the complete
   unpaired pools as before. No temporal independence or new dates.

I expect no stable advantage. A positive aggregate under all four splits
with four-bit H would be evidence against that expectation. The size of
the effect on these assignments cannot be read as bias in another study.
