# I3 · Do large changes in the first gap and the remaining rhythm persist together?

@kolascoco with OpenAI Codex · Exploratory replay · [Parent #1212](https://github.com/DenisSergeevitch/whales2human/pull/1212)

This first public commit records the relevant specification from a local five-question plan frozen on 22 December 2026. Outcomes were already known when preparing this branch. No new holdout is claimed. I2 was the primary comparison. The other questions were exploratory. No threshold search. Stop after one replay and reconciliation against the saved date results.

Use [S19A](../SOURCES.md#s19a-retagged-deployment) with the repository [Dominica extension](galapagos-ocean/extensions/DOMINICA.md) for [S06](../SOURCES.md#s06-depth-and-posture) release screening and deployment dates. All 14 dates, including overlapping S01 views, are spent. Group all tags by deployment date in [deployments.csv](galapagos-ocean/extensions/dominica/deployments.csv). No other source is pooled with those observations. No recipient is established. Shared activity, incomplete marks and differences among recordings can create apparent coordination.

## Sampling and models

Sort inside tag × REC. Break before and after ties, missing roles, release, dual_credit, nonpositive or incomplete intervals, count outside 2–41 or duration disagreement >0.1 ms. Break at adjacent start separation >10 s. These are retrospective support rules. No extrapolation across breaks. Focal means local 1. Other roles pooled except when matching exact local labels. Check I1–4 again excluding sw061b, with its truncated recording key. Group by deployment date, including all same-day views. Report counts by date, date-win fraction and range dropping one scored date without refitting. At least 3 eligible dates per comparison. No p values or population claims. Average observations within date, then give dates equal weight both in training and scoring. Train leaving each date out, standardize predictors on training only, intercept plus ridge 0.05 on weighted mean squared loss. Clip binary predictions to [0,1], project multiclass onto simplex. Brier (sum for multiclass), continuous MSE (mean across components). Gain = baseline loss minus expanded loss. No tuning. Direction counts as consistent only with positive mean, strict majority days improving and positive worst deletion. Smaller panels can be inconclusive even then. Include all directions.


## I3 coupled changes

Within each segment take successive focal calls, split at non-five focal or focal spacing >10 s. For strings ≥4 compare adjacent calls with two subsequent calls available. Opening change = absolute log first gap ratio ≥log(1.25). Tail change = L1 distance ≥0.15 in shares of remaining three gaps normalized by their own sum. A joint change persists if both subsequent calls are strictly closer to new than old in BOTH dimensions (log distance and L1). Compare joint and persistent counts per eligible opportunity to averaging all nonzero cyclic rotations of the tail change and survival indicators within each string, preserving their rates and serial patterns. Require consistent excess on both. Also show repetitions within threshold and conditional persistence counts. This proxy has no independent behavioral labels.

This descriptive comparison uses rotation in place of regression. Strings of length four have only one opportunity and cannot contribute to a nonzero rotation. Assess persistence after two subsequent calls.
