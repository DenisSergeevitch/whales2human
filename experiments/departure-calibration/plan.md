# T01 · Can an improving probability score locate a departure?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory method audit

Closest are [#172 and #2786](../../theories/failed/within-tag-listener.md) on the **same six dates** below. If adding tempo locates the departures, it should lower error even against a forecast with exactly the same risk distribution shuffled among comparable calls on the held date. If it only lowers excessive probabilities, shrinking forecasts without any sound may do as well. Unlike [#140](../listener-sensitivity.md) (a 3 m change at 20 s), use the actual 30 m crossing question and partition the score. See [movement guide](../../theories/current/listener-summary.md) and [T01](../../theories/current/dive-intention.md).

## What could this study detect?

Already known from #172 and its correction, 0/58 fast and 5/261 slower on one event date, line 223 and lines 932/935/938/940 before two crossings. Even perfect assignment gives only one date on which to test allocation to events. No absence test, progress check, new reservation or biological estimate. We can settle exactly which part of a score difference needs the pairing of a prediction with its particular outcome. We expect no such part for empirical rates trained without the only positive date. Challenge that prediction with a prior giving positive risk in empty training folds.

## Frozen input and forecast

Use only [the corrected manifest](../t01-listener-events.csv) at 3cfebc75c2d2655412ed790715ccee0383114324, SHA-256 `95b89c5076d2f372b1fe1b3776d468ccae54cd2e18d51787ebeb9278c2dd78d6`. Inherit the [#172 extraction](../t01-listener.py) as published. Read **all** rows with overlap and cross_tag_dup both zero. No other primary exclusion. Count overlap first. This is a fixed retrospective list, including its coverage and duplicate decisions. We do not rebuild it.

| Held date | Tag suffixes represented in input |
|---|---|
| 2014-04-16 | 106b |
| 2014-04-29 | 119a, 119b |
| 2015-03-02 | 061b |
| 2015-03-19 | 078a, 078c |
| 2015-03-26 | 085a |
| 2015-03-31 | 090a, 090b |

Train on the other dates only. April 24, 2014 has no rows. Bind all simultaneous tags, [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues, [S06](../../SOURCES.md#s06-depth-and-posture) pressure and any S19A reannotations together by date. No later dates. Previously inspected, potentially repeated animals. No extra views or original recordings used.

One forecast per retained opening at the fifth listed arrival of an S01 non-wearer role. Fast means first four gaps sum to <0.5 s. Pressure ≤10 m then, departed means >30 m among 600 samples starting at floor(10 × fifth arrival in seconds). The history available is speed in m/s (positive down, rounded to .001) over five seconds ending one second before click five, and the original descending flag at ≥0.9 m/s before rounding. Use three states, descending first, otherwise speed >0 or ≤0. No later marks, line numbers or outcomes as predictors. Keep the published labels even when descent may have begun. Shared situation is controlled locally as below. No synchronized caller movement, exact coverage intervals or pre-first-click posture in this table.

[Known faults](../../tools/known-faults.csv) limit interpretation. These 10 Hz tags exclude the 12.5 Hz pair and 133a clock problem. No compass or posture used. The shared clock is nominal with zero added offset, trailing five-sample pressure median. Initial pressure, late detachment, echoes, missing marks and duplicate views missed by the 2 ms rule cannot be resolved from these columns. The published screen uses whole calls. Do not claim real-time availability of the roster, source identity, attachment, arrival order, audibility or initiation. A tag recording an opening does not establish a listener.

## Calculation fixed before scoring

For each test row use the training fraction of departure **rows** Q, fraction H in its history state (fallback Q), and fraction A in its history state and tempo (fallback H). Test the incremental information in either direction. Report fast and slower mean forecasts and observed fractions. Also score zero, H/2, and (H+Q)/2 as sound-free controls. No tuning. Challenge with the same Q,H,A replacing each supported fraction k/n by (k+1/2)/(n+1), the symmetric half-count rule, before fallback.

Average within date then equally across dates. For every model report Brier mean (p−y)² and squared error of the date mean probability versus date prevalence. Assess **conditional calibration** on the same cells (date × history × tempo) for all forecasts, averaging (cell mean p − cell mean y)² weighted by row share within date. Show the common residual, mean within-cell variance of y. These are sample diagnostics and sparse cells inflate errors. For the primary A−H comparison split Brier change into mean calibration change, forecast variance change and minus twice the change in covariance of p and y within dates, using population divisors. Report separately the contribution on positive and negative rows. Repeat after deleting each date and refitting. Report all ranges, no row-based interval.

For each test date, condition on tag, exact REC, local whale role and history state. Uniformly permute the A probabilities inside each cell **without refitting**. The expected shuffled loss uses each p against every y in its cell equally. Count rows in cells with differing p and differing y. This tests allocation at fixed risk spread, even if a cell is too small to move. Also report unrestricted within-date shuffle. Compare with simple scaling by finding the factor on H giving the same Brier as A when possible in [0,1] (solve the quadratic, label as hindsight). No test label enters a fitted forecast.

Require lower Brier and conditional calibration error for empirical A than Q, H and both half-shrink controls, strictly lower Brier than its local shuffle and positive gain against H after each deletion. Failure retires the forecast on this table. No movable contrast means inconclusive allocation. Repeat both empirical and half-count comparisons without rows 932,935,938,940 (already tilting per #172), and separately dropping 935,938,940 to count the second crossing once. Neither is prospective selection. Check that changing held outcomes leaves probabilities fixed. Independently recount cells and scores by separate arithmetic, including a toy positive example to check the allocation test. Run `python3 -I experiments/departure-calibration/score.py` and `python3 -I experiments/departure-calibration/check.py` from the root (Python 3.10+, standard library).
