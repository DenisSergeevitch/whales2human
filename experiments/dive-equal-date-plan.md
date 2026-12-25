# Plan: W02 sound forecast with equal weight for each recording date

**Status: exploratory sensitivity analysis.** The 45 events in
`dive-events.csv` and the published W02 outcomes were examined before this
plan was frozen. This plan is committed before computing the new equal-date
null; it is not a new encounter or biological replication.

## Question and competing explanations

Does the fast five-click opening retain an advantage over a within-tag
exchange null when each recording date has equal weight? The rival
explanation is that the pooled advantage is driven by dates or tags with
more events, or by the caller's earlier descent rather than by the sound.

## Frozen scope and prediction

- Use all 45 derived caller events, seven dates and 12 tags in
  `experiments/dive-events.csv`; do not reselect events or use the spent
  later dates.
- Prediction time is the fifth click. The caller is the provisional tag
  wearer, not a demonstrated listener. The outcome is `away`: no sustained
  visit to the top 10 m for at least 20 minutes.
- The sound forecast is `fast == away`; the earlier-movement forecast is
  `descending == away`. Report both, but the primary comparison is sound
  versus the within-tag exchange null.
- Within each tag, exchange the `fast` labels while preserving the number
  of fast and away events. The exact null expectation follows from the
  hypergeometric overlap of fast and away labels. Keep every event of one
  tag in the same null group.
- For each date, compute observed correct minus expected correct, divided
  by that date's event count. Average the seven date differences equally.
  Also report the equal-date movement forecast and the sound-minus-movement
  difference. Positive values favor the corresponding forecast.

## Decision and uncertainty

A positive equal-date sound-minus-null difference is the planned direction.
Call the result robust only if it remains positive after deleting each date
in turn; otherwise report it as fragile or inconclusive. Report every date,
the largest date's contribution, and the whole-date sign-flip tail for the
equal-date difference. Do not treat the 45 events as 45 independent
biological replications. A null or sign reversal does not rescue W02; it
only qualifies the strength of the existing caller association.

## Verification

Run `python3 -I experiments/dive_equal_date.py`. A synthetic unittest must
check the exact tag null against enumeration and verify that equal-date
averaging differs from pooled event weighting. Independently recount the
published 45 events and the five sound/movement disagreements. No external
input is needed for this derived-data analysis; raw S01/S06 reconstruction
remains covered by `experiments/dive.py`.
