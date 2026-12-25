# Does matching rhythm predict how pressure and posture vary together?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

One of [twelve candidates](https://github.com/weals-theater/whales2human/commit/3ab08fd6a9de78584d13dfb9b923c949a0951c0f)
passed the initial screen. On 137 original S06/S19A windows history
gave .185298 and timing .183247, winning six of nine dates. The
smallest advantage on omitting a date was .000038. The original
results and other outcomes on these panels are known, including
[#936](https://github.com/DenisSergeevitch/whales2human/pull/936).
The held-tag and May scores for this outcome have not been seen.

At the fourth click of the other local role A after a wearer call P
forecast agreement over the next six seconds. For each second take
D as the absolute difference in endpoint pressure and S as absolute
mean sine of pitch on ten samples excluding the left endpoint.
Agreement is the fraction of the five transitions where both increase
or both decrease strictly. Predict more agreement with a closer
match in timing, measured as minus the absolute difference between
A and P in log ratio of third gap to first. The score and cue are
unchanged under pitch reversal.

Use T-936 windows, rates, coverage and three separate panels, keeping
tags with at least two retained cases for testing. History includes
log time between starts and both log opening spans, pre-mark posture
and pressure levels, changes and total variation, past agreement and
mean D and S. Compare history plus cue against history, training
median and substituting every other same-tag cue. Also compare a
control with separate signed log ratios of A and P added to history.
Test whether absolute mismatch helps on top of these two ratios too.
Train only on original tags excluding the entire scored date.
Use training scaling, ridge 10, free intercept, unclipped MAE with
equal date weights, and independent feature and fit checks. Repeat
using one window per P, and with linear interpolation for 134a.
Report failures, all date scores, omissions and central 95% gain
ranges from 9,999 resamples of scored dates with seed 42937.

Require ≥30 windows on ≥5 dates for a supported panel. Retire the
broad transfer for nonpositive mean slope or failing to beat history,
median or substitution on any supported full panel. A failure to
beat the separate-ratio fit after adding mismatch rules out claiming
specificity there. Require ≥1% gains against all, positive lower
bounds and omissions, restricted-panel wins and a supported new-date
panel to advance. Otherwise keep open. Two sparse dates cannot settle
transfer. No independent animals, reception or swim path assumed.
