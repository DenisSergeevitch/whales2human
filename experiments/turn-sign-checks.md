# T-309 · Additional guards before evaluating turns

Two design reviews flagged the shared sample at B's decision. An
error in that heading enters V and Y with opposite signs. Compare
the same cue and target with V from −4 to +1 seconds so that none
of V's samples enter Y. As separate timing checks move B's sensor
indices together by −2 or +2 ticks. The positive shift is for clock
sensitivity only. Keep A and the opening labels unchanged.

Take the original [plan](turn-sign-plan.md) literally for the main
test. Also test whether A beats cue-only damping **at the same
weight** anywhere in [0,1], using the union of both sets of slope
changes. Repeat versus the constant blend. These are descriptive
bounds. An apparent gain can still depend on one recording.
Check wraparound on synthetic data, invariance to constant offsets
on either tag and prediction invariance to missing future samples.

## After the primary scores

The 31 forecasts gave 9.304583° error against 9.054200° for repeat,
8.381002° for conditional damping and 7.771335° for no turn. Only
two cues were off. Removing 3510/3415 reverses the comparison to
repeat. A reviewer checked that pair and saw steep intermediate
pitch despite valid endpoint windows. The full-sample weight bound
against damping can also reverse without this pair.

Preserve the original eligibility. As **post hoc** challenges inspect
all ten-sample endpoints and all samples between them, separately
for both predictor intervals. Exclude a pair if absolute pitch ever
reaches 60° during either predictor span. Report the largest adjacent
wrapped heading step on A for 3510, the two endpoint pitch maxima
and the intervening range. Compare removing the whole REC containing
3510 (the record flagged in #248) irrespective of the pitch screen.
Check the continuous bounds on each reduced sample. Also compare
equal-event and equal-date weighting for the two cue-off cases and
show their contributions. These are diagnostics on the same data.
