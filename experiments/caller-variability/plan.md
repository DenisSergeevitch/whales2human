# T02 · Does timing variability help distinguish known callers?

Exploratory, 2026-12-22. Gero et al. found within-unit individual cues in
[5R1](../../discoveries/published.md). [Caller by type](../../theories/current/caller-by-type.md)
found that mean timing templates performed better on 5R1 than on 1+1+3.
The age-matched and shared-date checks were thin
([duration follow-up](../../theories/failed/duration-shape.md)).
We test whether the **spread** of a caller's timing improves a prediction
with the same mean templates. [T-846](../../theories/failed/code-spread.md)
predicted spread given a name. We predict the name given a new coda.
The catalogue has been used before. No encounter is an independent holdout.

## Population and decision

Use historical keys 1–4930 in [S01](../../SOURCES.md#s01-dominica-dialogues)
DominicaCodas.csv (Sharma et al., CETI and DSWP), revision 7228c8e, SHA-256
`53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
Keep complete dates in 2005–12 and four positive gaps in five-click codas.
Drop exact copies by calendar day and gaps in source order before requiring
known unit, four-digit non-placeholder IDN and type 5R1 or 1+1+3.
All dates are reused, including dates in W04 and in the cited analyses.
Later keys and concurrent views of later tag deployments are outside scope.

At the last annotated click predict the catalogue sender of that coda.
Each comparison gives two candidates known retrospectively to be annotated
on the same date, in the same unit and producing the same coda type. The target
is the sender of the current sound. There is no measured listener or subsequent
action. There is no verified direct path, clock comparison or independent
localization here. Published IDN credits remain proxies. There is no online roster.

## Frozen comparison

Hold out the entire target date. Each candidate needs a previous or later
reference date with at least two calls of the type in the unit. Training
uses all such dates. Exclude unqualified pairs. Each candidate center is
the equal-date average of the daily mean four log gaps. For each reference
day, estimate scalar variance by summing four-coordinate squared residuals
within that candidate-day and dividing by four times (calls minus one).
The shared variance averages reference days within candidate, then both
candidates. The individual model pools each candidate's sum of day variances
with three reference-day equivalents at the shared variance. Floor the
variances at 1e-8. Score by spherical Gaussian negative log likelihood with
equal priors, identical centers and either shared or individual variances.
Split ties within 1e-10. No test gap sets a training quantity.

Average accuracy within candidate first, then candidates within pair, pairs
within type and date, types within date and dates equally. Report both types,
counts, abstentions, individual misses by locator, leave-one-date-out influence
with retraining and the effect of dropping the largest date. Swap all paired
credits together by date for a descriptive one-sided sign-flip comparison.
At least eight dates, two social units and four unique IDs are required. The
prediction passes only with at least five percentage points over the common
spread model and positive gain after any single date deletion. Smaller gains
fail that rule. Inadequate coverage is inconclusive.

Run `python -IB experiments/caller-variability/score.py /path/to/DominicaCodas.csv`
and verify the decisions with a second implementation. The input stays private.
