# Does repetition change the timing cue once both roles have had time to return?

22 December 2026 · @vicistomin with OpenAI Codex · [T02](../theories/current/shared-rhythm.md) · Exploratory, before computing these contrasts.

[PR #1246](https://github.com/DenisSergeevitch/whales2human/pull/1246) reports that the pause before an observed start helps predict a switch of local role. Making three timing effects depend on whether the previous role repeated saved another 0.00308 Brier points. I have seen its summary, code at [8928c1c](https://github.com/kolascoco/whales2human/blob/8928c1c76dcb325bf543c8856604df29993577a7/experiments/pause-and-role.py), the earlier role and timing studies, and these recordings in prior work including #10, #22 and #38. No date is fresh.

**Prediction.** Repeating a role changes how timing predicts a handoff, even after conditioning on how long both roles have been quiet in the annotations. A rival is that elapsed time has a curved relationship with return and that a run simply gives the other role more time to return. A second question is whether any advantage is available *before* the next start. This is a separate submission, leaving #1246 untouched. Compare the own-cycle control in [#465](https://github.com/DenisSergeevitch/whales2human/pull/465) and the turn-order failure in [#669](../theories/failed/turn-memory.md).

## What counts

Use the [S19A](../SOURCES.md#s19a-retagged-deployment) CSV (SHA-256 in [inputs.sha256](inputs.sha256) as `retag.csv`) and the [Dominica extension](galapagos-ocean/extensions/DOMINICA.md) at upstream eb7e8c5f0. Join `retag_context.csv` by source row including header, verify tag, join `deployments.csv` by tag. These are derived screens, not a sensor reconstruction. Ignore supplied pairings and histories. Keep each date intact across all views in leave-one-date-out prediction. The 14 days below overlap earlier studies and include previously spent dates. No reservation or independent replication.

| Year | Month-day and tag suffixes, grouped by date |
| --- | --- |
| 2014 | 04-16 106a/b, 04-24 114a/b, 04-29 119a/b |
| 2015 | 03-02 061b, 03-19 078a/b/c, 03-26 085a, 03-31 090a/b, 04-01 091a/b, 04-07 097a, 04-10 100a/b |
| 2016 | 04-12 103a, 04-24 115b, 05-12 133a/b, 05-13 134a |

Reconstruct #1246's selection. Sort by start (`TsTo` seconds, row breaks ties) within tag and REC. Break at tied starts, missing binary focal flags, motion other than ok, dual credit, count outside 2–41 or nonpositive active intervals, or summed gaps differing from duration by over 0.1 ms, in that order. Break if consecutive starts are over 10 s apart. For each fourth or later start X use the last three P, Q, A. Require P, Q, A, X not to overlap their immediate predecessor within the four. The endpoint is whether X has a different local role from A, conditional on the next qualifying recorded start. Report how many of the 970 published windows and 401 switches we recover. Stop and explain before extending if these differ.

Call the latest earlier row with a different role from A in the segment B, if one exists. Select B **without** looking at X's label. Use onset order. An unfinished B at A's onset is unavailable for the recovery comparison. Flag absence and use zero for unavailable B quantities. Boundaries, dual credits and validity of X are retrospective sample screens. They are never predictor columns. A start marked on the same tag need not have reached another whale. The clocks describe annotated arrivals only.

## Comparisons fixed before scoring

1. Reproduce the reference. Baseline columns are focal A, A's count and log duration, distinct roles among P/Q/A, Q=A and P=Q=A (equality means role). Add the immediate pause alone for the headline check. The additive timing fit includes log1p seconds since A ended at X, log1p pause from Q's end to A's onset and log A's final interval. The interaction fit adds copies of these three terms multiplied by Q=A.
2. **Primary.** Give the additive fit both clocks. Add exp(−seconds since A ended), B available, B focal, log1p seconds since B ended and exp(−seconds since B ended) at X. Use zeros for both B transforms if unavailable. Compare with adding exactly the original three products. Show an intermediate A-only curvature control and a B-available-only refit. These checks cannot identify a physiological recovery process.
3. **Advance check.** Among B-available cases still waiting 250 ms after A's last annotated click (strictly later X), predict that X will be B. Count third roles as misses for the B outcome, never drop them. Use the same augmented baseline measured at that landmark, omitting the now constant A pause and its transform. Compare adding the two remaining products. No X time, identity or later intervals enter either feature vector. This is conditional on a subsequent recorded start within the original horizon and the same retrospective screens. It cannot certify a live end detector. Check that changing X after the landmark leaves the predictors unchanged.

Use #1246's linear probability ridge with unpenalized intercept, training-date weights summing to one (equal dates, then equal rows), training-weighted standardization, scale 1 for SD ≤1e−10, penalty 0.05, clip predictions to [0,1]. Score held-out squared probability error, mean by date then equally across dates. Positive gain is baseline minus added loss. Print daily counts, positives, errors, pooled gain, gains after deleting each date with refits and paired examples in both directions. Independently reconstruct key counts and scores.

For each main comparison rotate only the repeat indicator used in the products within each tag and REC in time order. Keep the actual main effects, timing, outcome and folds. Refit for 199 independent sets of uniform cyclic offsets including zero, Python Random seed 1246 per comparison. Report movable support and the add-one fraction gaining at least as much. This is a disrupted-alignment check, not an exchangeable null. Also refit with only the alphabetically first tag per date and with at least 100 ms clearance between each adjacent pair of the four rows.

Require at least six dates, 30 outcomes of each kind and 30 examples of each repeat state. Below that, inconclusive. Retire a nonpositive gain. A candidate needs gain ≥0.002, wins on a majority of dates, positive gain after every date deletion, positive gain in both sensitivity refits and a rotation fraction ≤0.05 with at least 30 movable rows. Otherwise inconclusive. Judge advance separately. Do not select a different pause threshold or interaction after scoring.

Replay from the root with Python 3.12 and NumPy using `python3 -I experiments/role_recovery.py "$D/retagged.csv" --details`. Report exclusions, local row locators and both forecasts. Check against an independent reconstruction. Publish no original tables.
