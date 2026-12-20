# T-88 · Stress tests after the primary score

The [frozen test](third-click-plan.md) failed (509 cases, date-equal 25.502 vs 22.951 ms, hindsight saving 0.144491 ms). I saw the full primary output, including one improving day, its 12 adjacent targets with all-positive surprises and baseline underestimates, and a negative predicted gap. These diagnostics are exploratory. They cannot change the verdict.

1. Did impossible predictions sink the rule? Clip forecasts to the 15–600 ms scoring window, recompute the 1/4 result and the best possible constant weight, including clip points as knots.
2. On the improving day (24 April), keep B fixed. Try every cyclic shift of A surprises separately in each ordered role pair, including zero. Rank the real pairing by mean absolute error and report ties. This asks if any advantage needs correct turn pairing. No significance test.
3. On all dates allow a different weight on each date, even chosen with the answers. Report each optimum, the average upper bound for that wider class, and the shared-weight bound omitting the improving day from scoring only. No refitting or deployment of these weights.

## Correction after the four-date analysis

[PR #104](https://github.com/DenisSergeevitch/whales2human/pull/104) challenged our assumption that a repeated S05 label identifies a continuing role. We had already seen all scores. We confirmed that every label above 1 has its predecessor at or within seven seconds before it, including ties. The correction is exploratory. The original [transfer lock](third-click-transfer-plan.md) and numerical result stand as a comparison of annotations.

We then checked how many P–B links cross a return to label 1 and repeated the calculation using just that reset flag and position since the reset. This does not independently recover the detector's algorithm. The label-1 flags still come from the table. As a further sensitivity, keep only the three other dates and show the result when B is restricted to label 1 there. Neither fewer dates nor a restricted sample can pass the original four-date gate.

### Can timing alone reproduce the labels?

A check retaining the resets is partly circular. An independent analyst found that ordering starts in connected groups of overlapping calls also matches 5,714 labels and that adjacent overlapping calls always increment. We saw those counts and mismatches, including some equal endpoints, before this exploratory reconstruction.

Number rows within each recording by ascending start and source row. Try assigning each call one plus the **largest generated label** among earlier calls that still overlap its start, or 1 if none do. Use the complete annotated span (sum all gaps including internal zeros), rounding to nanoseconds. Check both strict overlap and counting equal endpoints as overlap, plus the simpler alternative of counting active calls instead of using the maximum label. Compare against every original label and recompute the scored triples. The reconstruction is retrospective and can use later marks. It is not a new predictor, a proof of how the table was generated or a source assignment.

The maximum-overlap rule matched all labels including equal endpoints and all but two excluding equality. We therefore add one final availability check after seeing that result. On each of the 644 original birth rows, replay the same reconstruction using only marked clicks at or before B2, treating every call as ending at its last mark so far. Compare B's reconstructed number to the full-span value. This tests whether this reconstruction needs future marks for those cases, not whether the original annotator used this rule. Keep all 644 in the original score and do not turn the partial reconstruction into a new predictor.

After scoring we checked numeric precision and reversed tied starts. Rounding endpoints to microseconds preserves the full match. Retaining all decimal tails misses one comparison by two quadrillionths of a second. Neither time representation is evidence of the instrument’s physical resolution.
