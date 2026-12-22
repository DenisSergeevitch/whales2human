# T02 · Can the ten-second forecasts in #255 share one timeline?

@aumkara · 2026-12-21 · Exploratory check of
[@yesetsissenov's #255](https://github.com/DenisSergeevitch/whales2human/pull/255)
for [shared rhythm](../theories/current/shared-rhythm.md).
OpenAI GPT-6.3 Astra read the [development plan](https://github.com/yesetsissenov/whales2human/blob/556e9b0f5aa1f102dee80e6f6352396a5431a6a9/experiments/floor-holding-plan.md),
[transfer plan](https://github.com/yesetsissenov/whales2human/blob/41e4fc176a5dfb3f22a57d24789607fd2909cee4/experiments/floor-holding-transfer-plan.md),
[implementation](https://github.com/yesetsissenov/whales2human/blob/556e9b0f5aa1f102dee80e6f6352396a5431a6a9/experiments/floor_holding.py)
and [report](https://github.com/yesetsissenov/whales2human/blob/556e9b0f5aa1f102dee80e6f6352396a5431a6a9/theories/current/floor-holding.md).
We know the per-date scores, 281 forecasts, +.00256 gain,
two improving dates, .028 frozen versus .003 post hoc, and that
omitting April reverses the mean. We have used S01 and sw103a before
and know about the partial-overlap issue from the review of #269.
Keep the coded eligibility, including its overlap convention, unchanged.
No new fit on transfer dates, spent S01 dates or invented encounters.

## Reconstruct the frozen forecasts

At the last click of each valid cue, does more activity by the same
role predict a higher chance of **no other marked role starting**
in (end, end + 10 s]? The rival is that adjacent forecasts reuse the
same seconds and the same return. Role is local; exposure, identity
and completeness are unknown. Treat the outcome as a property of the
annotations. A later mark cannot prove continuous observation.

Use the seven [S01](../SOURCES.md#s01-dominica-dialogues) development
tags (106a, 114b, 119a, 061b, 078a, 085a, 090a), one per date.
Train once. Apply to [S19A](../SOURCES.md#s19a-retagged-deployment)
sw103a and [S04](../SOURCES.md#s04-may-recordings) sw140b and sw143a
from the pinned manifest, first sheet sorted by onset. Follow #255:
omit sw140a, sw140b_27, sw143a_8 and any sheet without binary focal
labels. May pools all nonfocal calls. Show omissions. If sources are
missing, report the gap and withhold the three-date comparison.

Require at least three clicks and all gaps in (0,1] s. Within REC,
reject another role starting during the cue or active across its end,
or a last start less than 10 s after its end. At cue onset count other
and own starts in the previous 30 s. Baseline: other count, log(1 +
age of last other start capped at 60 s; use 60 if missing), log cue
duration, five click-count indicators (≤3, 4, 5, 6–9, ≥10). Add own
count. Logistic regression, unit penalty on standardized slopes,
free intercept. Brier gain = baseline minus augmented error by date,
then equal dates with ≥5 cases. Match counts, predictions where
published and scores to printed precision before interpreting.

## Two checks at those predictions

1. Reproduce both 1,000-draw tails with the published random stream,
   including the power draws between them. The original decision
   requires positive mean and at least two improving dates with
   (1 + exceedances)/1,001 ≤ .0125; a nonpositive mean fails, other
   cases are inconclusive. Keep that decision. At **fixed scored cue
   starts**, another scored cue of a different role inside a window
   forces the outcome to zero. Count these windows, records with at
   least one, independent baseline draws contradicting at least one,
   and the exact chance of avoiding all such contradictions. For the
   residual permutation reconstruct the implied baseline probability
   plus exchanged residual. Count nonbinary and out-of-range values
   (tolerance 1e-10), and the number of draws containing any. These
   diagnose the interpretation as timelines; a residual contrast can
   be calculated algebraically without simulating actual observations.
2. How much does weighting overlapping windows matter? Within each
   REC, across all roles, retain the maximum possible number of
   disjoint (end, end + 10] windows. Touching is allowed. Report
   earliest-finish greedy selection and sharp minimum and maximum
   Brier gain among **all** maximum-size selections by date and overall.
   The extremes use outcomes and only bound sensitivity. Compute
   them by interval scheduling, checking witnesses. A direction is
   stable only if every selection retains a positive mean and ≥2
   positive dates. A date reduced below five makes this diagnostic
   inconclusive; retain it and show its size. Omit each recording in
   turn from the original scores at fixed fits; show a win, loss and
   a concrete overlap. Disjoint windows can still share histories.

Check with separate selection, fit and scheduling calculations. No
new hypothesis test or adjustment to rescue either tail. A positive
result would still require new complete, localized recording dates.
Replay: `python3 -I experiments/floor_windows.py "$D" --details`
with NumPy and xlrd. Keep inputs and detailed output outside Git.
