# I5 · Do pulse spacing and rhythm contribute distinct information across three label tasks?

@kolascoco with OpenAI Codex · Exploratory replay · [Parent #1195](https://github.com/DenisSergeevitch/whales2human/pull/1195)

This first public commit records the relevant specification from a local five-question plan frozen on 22 December 2026. Outcomes were already known when preparing this branch. No new holdout is claimed. I2 was the primary comparison. The other questions were exploratory. No threshold search. Stop after one replay and reconciliation against the saved date results.

Use [S19A](../SOURCES.md#s19a-retagged-deployment) with the repository [Dominica extension](galapagos-ocean/extensions/DOMINICA.md) for [S06](../SOURCES.md#s06-depth-and-posture) release screening and deployment dates. All 14 dates, including overlapping S01 views, are spent. Group all tags by deployment date in [deployments.csv](galapagos-ocean/extensions/dominica/deployments.csv). No other source is pooled with those observations. No recipient is established. Shared activity, incomplete marks and differences among recordings can create apparent coordination.

Separately use [S02](../SOURCES.md#s02-pacific-codas) Galápagos dates for label reconstruction. All dates are spent. Labels may depend on the repertoire itself.

## Sampling and models

Sort inside tag × REC. Break before and after ties, missing roles, release, dual_credit, nonpositive or incomplete intervals, count outside 2–41 or duration disagreement >0.1 ms. Break at adjacent start separation >10 s. These are retrospective support rules. No extrapolation across breaks. Focal means local 1. Other roles pooled except when matching exact local labels. Check I1–4 again excluding sw061b, with its truncated recording key. Group by deployment date, including all same-day views. Report counts by date, date-win fraction and range dropping one scored date without refitting. At least 3 eligible dates per comparison. No p values or population claims. Average observations within date, then give dates equal weight both in training and scoring. Train leaving each date out, standardize predictors on training only, intercept plus ridge 0.05 on weighted mean squared loss. Clip binary predictions to [0,1], project multiclass onto simplex. Brier (sum for multiclass), continuous MSE (mean across components). Gain = baseline loss minus expanded loss. No tuning. Direction counts as consistent only with positive mean, strict majority days improving and positive worst deletion. Smaller panels can be inconclusive even then. Include all directions.


## I5 separate acoustic layers

* Clan. Use assigned GAL five-click rows with four positive gaps. Predict supplied clan beyond centered year, year squared and log duration using four shares. Also hold out entire years with all test classes represented in training. Skip folds missing classes. Score by day.
* Wearer. Valid focal fives with ≥3 positive first five IPIs, known code recurring on ≥2 eligible dates. Predict code beyond depth, signed speed, pitch, roll, turn and acceleration variability. Compare log median IPI and timing (log duration, four shares) separately and jointly, including unique increments. Check same-unit feasibility with ≥2 recurring codes within one unit, ≥3 dates. Holdout does not remove confounding by social unit or correlated deployments.
* Physical state. Consecutive focal fives within 10 s with pulse data in same segment. Predict change in pre-call signed speed from changes in depth, pitch, roll, turn, acceleration variability and elapsed time. Compare added pulse and timing differences as above. First differences remove fixed wearer/tag offsets. Overlapping sensor windows and depth-speed coupling limit inference. Require consistent unique gains to single out a feature. No joint identity inference across archives.

Assess labels after the call. Require a unique gain over the competing feature set. No known listener or prospective movement outcome.
