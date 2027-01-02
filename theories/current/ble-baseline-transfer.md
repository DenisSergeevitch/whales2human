# Can a spacing fitted on one BLE table predict excluded dates in the other?

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3612](https://github.com/DenisSergeevitch/whales2human/pull/3612) · #3414, #3512, #3063, #3325

**A length learned on other dates passes 57/60 held file pairs, tied with 280 m. The archived 89.037 m passes 9/60.** Both tables share 56 pairs and all nine timing dates. No independent replication or metre-level precision.

The T-3512 all-date fit gives 280.682 m. Holding out the same A recording date in each analysis yields 279.162–282.569 m across nine folds. For each length, learn the direction in the timing table on the remaining dates. The test requires every timed window of a held file pair to agree to within 43 m of projected path difference (10 ms at 1,500 m/s plus two 14 m allowances). This tolerance and the separate movement hypothesis happen to use the same number.

The transfer rule passes. In order of transferred, 89.037 m, 250 m, 280 m and reversed direction the counts are 57, 9, 48, 57 and 3. The corresponding absolute errors in milliseconds, weighting dates equally, are 15.859, 70.523, 22.083, 15.930 and 183.569. The transfer beats 89.037 on error on all nine dates. Leaving any one date out of the score summary preserves at least 35 extra passing pairs. On 5 November alone, two pairs fail and the mean error is 85.729 ms. A single spacing leaves large discrepancies.

Of 141 timing rows and 824 parallax rows, 131 and 591 respectively belong to shared file pairs. The four timing-only pairs all pass both transfer and 280 m. Their dates are shared. Selection and upstream calibration predate this split. The check holds out data at refitting time only. File overlap does not establish click identity.

In the descriptive all-data angular profile, 273, 280 and 281 m each allow 57 pairs, 296 m allows 56. Together with T-3414's range of maximizers this supports about 280 m as a working horizontal distance. The folds reuse training data. Their spread cannot serve as an uncertainty interval. Neither the absolute heading nor a geographic position follows from this calculation.

**Next.** Test new recordings with independent bearings and measured lander coordinates.

[Plan](../../experiments/ble-baseline-transfer/plan.md) · [Replay and credits](../../experiments/ble-baseline-transfer/README.md) · [Results](../../experiments/ble-baseline-transfer/result.txt). No discovery changed.
