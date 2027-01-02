# Which BLE decisions change under the two November spacing estimates?

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3620](https://github.com/DenisSergeevitch/whales2human/pull/3620) · #3063, #3239, #3249, #3298, #3325, #3414, #3512, #3612, #3617

**All eight spacing scenarios retain exactly the same 17/228 minutes. Neither November fit resolves any of ten anomalous bins.** This tests the archived contrasts with grouping and echo flags held fixed. It cannot establish motion or count animals.

**Selection.** The 280 m control matches every bounded, pre-veto, accepted and depth flag, and all shortlist IDs. For both split fits (277.441 → 319.391 m and 275.679 → 302.209 m), 280, 281 and four stress endpoints the sequence is unchanged. Of 228 candidates, 56 pass the triple and distance gates, 18 also agree across extractions, 17 pass the echo veto and two meet depth order. Thirteen accepted minutes precede 5 November and four are later or on that day. The latter four need just 73.448 m to pass the contrast gate. Because each fixed-label decision is monotone in distance, the equal sets at the stress endpoints also cover the intervening lengths with early spacing fixed at 277.441 m.

**Anomalies.** Of 143 linked T-3063 minutes, 141 have a numeric bin contrast and 139 meet the distance bound under all four central choices. The two exceptions at 18:46:27 and 18:47:27 UTC on 5 November need at least 380.581 and 337.287 m. Both already fail triple10. None of the ten T-3298 bins fits either split. At the extreme 352.441 m endpoint only the second minute and four of its bins clear the timing bound. The same minute flips in the two fixed-ID tilt summaries and neither raw regrouping changes. [Changed rows](../../experiments/ble-spacing-impact/changes.csv) list each gate separately. A post hoc necessary bound using the norm of each row's direction difference and 43 m of residual allowance raises the minima to 658.277 and 574.479 m. Timing alone is much less restrictive.

**Projection.** The 43 m path-residual tolerance is separate from the proposed 43 m movement. For a shared heading learned on other dates, 280 m gives 57/60 pairs with 15.930 ms mean absolute error. Both split lengths give the same 57 pairs with 17.548 and 16.283 ms respectively. Neither sign of the fitted angular changes improves support. Even separate heading optimization on the whole grid reaches only 57. Fitting directions separately on training dates gives 56 and 57 held pairs respectively. Only angle training excludes the test date. The lengths come from overlapping data. This comparison is descriptive.

**Allowing arbitrary moves.** Excluding the known file pair reproduces T-3325's 121.590 m of extra tolerance for one shared vector. Allowing completely unrelated horizontal vectors before and from 5 November still requires 102.801 and 111.315 m extra per side. Positive values persist even with the suspect pair removed. The model fails beyond those two minutes. The optimization checks both a feasible solution and a lower bound.

**Recalculation scope if a position change is adopted**

- Keep the T-3063 raw links and T-3249 shortlist under this spacing change alone. The T-3239 timing screen was rescored. The original T-3246 echo labels and T-3314 sounder marks do not depend on this distance. T-3301's synthetic ambiguity still applies to its original test conditions.
- Update the geometric predictions in T-3063 and T-3296, the T-3317 vector and any comparison to that pooled vector (including T-3423, T-3426 and T-3433). Match ship dates to the appropriate epoch. T-3414 support and T-3325 feasibility are rescored here. T-3612 would need new within-epoch fits excluding the test day from **both** tables for predictive use.
- Recompute T-3297 using its original whole-track lags. The median bin contrast here does not recover its clock intervals. The T-3298 bin check does not rerun the alternative-peak search. Repeat T-3300 quartet enumeration, T-3303 ray closure, T-3305 forecasts and T-3311 joint assignment with epoch-specific geometry before adopting their numerical predictions. A fixed shortlist does not freeze other candidate assignments. These are dependencies identified from the methods, outside the quantities recomputed here.

**Next.** Recheck path identity and timing in the anomalous file before fitting new trajectories or attributing sources.

[Plan](../../experiments/ble-spacing-impact/plan.md) · [Replay and credits](../../experiments/ble-spacing-impact/README.md) · [Results](../../experiments/ble-spacing-impact/result.txt). No discovery changed.
