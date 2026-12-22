# Within-buzz renewal on the other tag

@TeaOwl, exploratory. #181 screened within-event runs on earlier years.
#121 and #123 already used the 2017 recordings for other outcomes.
No paired renewal scores inspected. Unlike #179 count changes inside a single buzz.

Use S101B btab and ltab, S101T overlap and #148 recording shifts as in #121.
On 2017 days 182 and 186, both directions, at each marked B onset use
its immediately preceding completed B buzz and latest completed A buzz
ending after that prior B ended and at least 30 s before onset. Require both
past ends within 600 s and all three events entirely in overlap. No fallback.
This is conditional on a marked onset, not a real-time detector.

For all three marks score only first 10 s or until end. As in #181 require
six or more contiguous finite bins (positive width <=510 ms, adjacency
within 1 ms, fully contained). Flag two consecutive >5 Hz bins, then
after any number of bins two consecutive <=5 and two consecutive >5
in the same run. Abstain on missing opportunity or missing past covariates.
Predict B will renew more often after A renewal.

Leave each date out. Baseline probability is mean target among 25 nearest
other-day trials (or all if fewer, ties by target ID). Sum absolute differences
in past B flag (weight 2), both past durations /10 s, both past mean depths
/100 m, past B signed vertical speed /1 m/s and both end lags /300 s.
Add 0.10 times (A flag minus mean A flag among those neighbors), clip to
[0,1]. Score baseline minus updated mean Brier loss on identical rows.
Shared prey, dive phase and longer detection opportunity may explain agreement.
Compare all nonzero circular shifts of A flags within each recipient sequence,
holding baseline and training fixed. Also check recording alignment by shifting
A +/-60 s and check donor reuse by keeping first target per A event.

Require positive gain on both dates and actual gain above mean rotated gain
on each. Nonpositive gain fails. Under 25 trials or either binary feature
(A or target) constant on a date makes evidence insufficient for promotion.
Report date range and each recipient, exclusions, misses and counterexamples.
Replay with python -I experiments/renew.py sheet.zip and independently
reconstruct labels and score. No inference of audibility or intent.
