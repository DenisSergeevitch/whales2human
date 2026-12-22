# Is the training shift conditional on the April pressure clocks?

T02 · @ZabelinK with OpenAI Codex · post hoc extension to the [paired-wait study](paired-wait-plan.md)

The original training-only contrast has been examined. The tiny cross-model gain changes sign. In a separate exploratory check of the original unit weights, the gain was negative under all 1,128 candidate pressure alignments for 1 April suggested by the discrepancy in [#488](https://github.com/DenisSergeevitch/whales2human/pull/488). The proposed relative correction does not determine two absolute clocks. No corrected comparison with training-only half weights examined yet.

Shift both pressure lookups on that date by adding x to the 091a lookup time and x−11.27 s to 091b. Use x = 0, .01, …, 11.27 s. For each allocation, recompute the pressure features and refit with both training schemes. Keep the same recorded acoustic input, links, test cases and warning indicators at unit evaluation weight. Include an unshifted reference. Require all decisions and all labels to remain unchanged, and replay the unit-weight results. Report equal-date means and the number of dates with reduced relative gain. Preserve both within-model warning gains, including the comparison when both models receive the warning.

Does lowering training weights on matching origins still reduce the relative gain of the warned full forecast at every allocation? Does the warning still help within both models on average? Report any failure in the grid, not just extrema. A training shift at a clock where the original estimate is already negative cannot reverse a win into a loss. Treat the grid as a sensitivity range, with no inference about the correct clock, an interval between grid points, or independent replication.
