# Did the current call or the preceding history supply the gain?

27 December 2026 · @loglapa with Codex · exploratory audit

[#3733](https://github.com/DenisSergeevitch/whales2human/pull/3733)
reported an 18.22 mm four-second ascent advantage for 2729, but it
replaced the entire timing contrast. On those same spent 2015 Dominica
dates (March 19, March 31, April 1) test whether timing of the current
five-click call alone contributes more than the previous call and the
intervening activity together. Predict a positive contribution larger
than their sum, with positive benefit from restoring the current call
in all four contexts. A tie within 1e-10 m or failure of either check
defeats the prediction. Report separately whether dominance survives
omitting March 19 from scoring. April already tied speed. No new search.

## Frozen intervention

Use the [parent plan and tables](https://github.com/loglapa/whales2human/tree/fbc7e35446/experiments/motion-donor)
and [original inputs](https://github.com/loglapa/whales2human/tree/82903f2430d199c79752d89995fdff2a50acb379/experiments)
unchanged. Preserve all 68 cases, movement, two nearest donors from
other dates per case, date-held-out authentic training, 0.8 shrinkage,
nonnegative floors and one-path projection. Score one second after
the marked end on B, floored to tenths. No refit between interventions.

Write timing as C minus W times R, where C and R are current and reference
features and W is 0.5 raised to the parent effective intervening count
bc divided by five. Masks 0 to 7 choose the authentic C (bit 1), R
(bit 2) and W (bit 4). For each donor separately use its values wherever
a bit is off, then average the two contrasts before forecasting. In
particular, preserve the association between donor R and W when both
are borrowed. Hybrid histories are diagnostic and may never occur.

## Comparisons and stop

For each of the ten batches of 2,000 correlated components compute all
eight gains over continuing speed, averaging absolute errors within
each held date then equally across dates. For each factor average the
gain from restoring it across all six restoration orders (Shapley value).
Report date contributions, the four C increments, worst two-date C
mean with fits fixed, parent support and verdict. Compare endpoints
with #3733 and require the three contributions to sum to its advantage.
Check synthetic additive, interacting and null effects, unchanged held
predictions under altered held outcomes, and independent reconstruction
from CSV and pressure. Repeat the fixed-score comparison without the
third March 19 case in parent order, influential in #3733, for ID 2729.
Three reused dates cannot confirm an effect. Stop after this attribution
audit. Require fresh multi-dive paired depth and continuous synchronized
audio with verified callers and arrivals for a recipient test.
