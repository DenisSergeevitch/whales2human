# Does variable vertical speed forecast a feeding buzz one minute ahead?

@eugeneasib with OpenAI Codex · exploratory. [Pérez-Jorge et al.](https://doi.org/10.1186/s40462-023-00393-2) estimated buzz counts within segments. [T-621](../../theories/failed/azores-buzz-order.md) asked whether buzz order forecasts movement. [#3351](https://github.com/DenisSergeevitch/whales2human/pull/3351) used Azores donors for a Norwegian forecast. Here the target is a later minute of the same wearer. The [alignment audit](https://github.com/eugeneasib/whales2human/blob/cbfe9e9598e2422b48eea62d1886c235b5b52515/experiments/azores-joins/plan.md) found ambiguous dive links and conflicts with a common duration. I know the earlier results and some segment counts. No scores for this comparison seen.

## Forecast

Use only [S340A, Pérez-Jorge et al. (2024)](https://doi.org/10.1594/PANGAEA.964726), CC BY 4.0, as pinned in the [T-39 reader](../paired-records/audit.py). Verify one distinct specimen per event and 12 tags. Take every triple A B C of unique tag minutes exactly 60 s apart within a dive, including windows across midnight. Keep only 60 s rows. Require finite mean depths in A and B, nonnegative finite vertical velocity variance in B and nonnegative integer buzz counts in all three. Report exclusions. Never bridge gaps or join another table.

At the end of B predict a positive count in C. The baseline uses B depth, signed and absolute depth change from A, log(1 + buzz count) separately in A and B, and log(1 + minutes since the first published 60 s stamp of this dive) at B. Add log(1 + B vertical velocity variance). Use natural logs. As a deliberately retrospective control, add the published C dive phase to each model as training-category indicators including a missing category if needed. Unseen levels get zeros. No phase in the primary comparison.

## Tests

Hold out each tag in turn. Fit logistic regression minimizing mean binary log loss plus 0.01 times the sum of squared slopes, with free intercept. Weight tags equally and rows equally within tag. Center features at their weighted training means and divide by their weighted training population SDs. Drop training constants. Report Brier scores per tag and their equal-tag mean. Gain is baseline minus augmented. With the same weights, report predicted and observed rates in five equal-width probability bins, left closed and including one in the last, and the weighted mean absolute gap over occupied bins.

Rescore primary predictions without refitting on two successive restrictions.

1. Require every 60 s stamp from the first through C to be consecutive and unique in clock and original event file order after selecting 60 s rows.
2. Additionally require that a common positive integer duration D gives floor(D/w) observed segments for every available width w in this dive. The authors describe dropping incomplete final windows. Use other widths only to check coverage, never as predictors.

Report retained tags and rows, gain and calibration at each step. Check selections by a separate file scan and probabilities by a second optimizer within 0.000001. Require positive primary gain, wins on at least seven tags, no increase over 0.01 in absolute calibration gap and positive gain on both restrictions with at least six tags apiece. Insufficient coverage leaves the result unresolved. A gain confined to future phase or uncertain ordering cannot qualify. This is a conditional forecast on selected dives with recorded follow-up. A buzz marks a possible attempt. It establishes neither capture success nor communication. The segment clock cannot verify online feature availability.
