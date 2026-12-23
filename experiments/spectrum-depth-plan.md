# Does depth improve the forecast of a spectral category?

Test adding p alone to the stated baseline. Pressure proxy only.

Exploratory caller-state study on seven S06 dates, previously examined.
Use recipient_turn.PRIMARY and RELEASE with a 30 s cutoff before
suspected release. S19A rows, vowel_move.Coda.valid, n>=3, exclude
vowel_move.flags across ALL tags grouped by day of year. Join S58B by
coda number, focal True, same name, duration within .001 s of summed
gaps. Require handv a/i. For automated sensitivity independently select
autovbycoda a/i with matching focal and name, same metadata requirements
except no hand label required. For each panel sort by start on each tag.
Take sample floor(TsTo*10) strictly before release guard, >=100 samples,
and require coda end before guard and inside file. For history take
last eligible same-tag call ending before current start, within 30 s
by onset. Use all calls, setting missing previous i to 0 with a separate
history-present indicator. Retrospective comparison after rhythm is known.
One row per series. Target i=1. Use log summed gap duration, click count,
one-hot guy_coda_type (all levels, no pooling), history-present and prior i.
Add or control sensor features as specified below. p is depth at onset.
Use leave-one-date-out logistic regression with training mean and population
SD (constant SD set to 1), unpenalized intercept, penalty 10/2 times sum
of squared standardized slopes on summed negative log likelihood.
Average Brier within date then equally over dates. Require >=4 dates
with both labels, .002 mean gain and gains on >=4 dates, positive gain
after dropping any evaluation date with fits fixed and on automated
labels. Otherwise retire if adequate coverage, else inconclusive.
All three parallel tests share dates. No causal inference or replication.
Report errors, counterexamples and per-date support. Verify independently.
Run python -IB experiments/spectrum_depth.py INPUT.

## Timing challenge after first scores

Initial independent score .088603 to .080855 on manual labels.
Post hoc, test whether the same gain can be obtained from depth
60 seconds earlier. Compare current and lagged features, retraining
both on the same supported rows with the same folds. Also test current
depth added to the lagged model. As a context control, rotate current
depth over the eligible calls of each held-out tag in chronological
order, all nonzero shifts with fitted coefficients fixed. Report
average loss and date wins. These controls reuse the data and cannot
establish pressure causation. Repeat on automated labels.
