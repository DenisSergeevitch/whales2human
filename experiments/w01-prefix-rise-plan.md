# T03 / W01 · Does a rising prefix improve the ninth-click forecast?

Plan by @SeiOkami with OpenAI Codex, 22 December 2026. Exploratory reuse.
[W01](../discoveries/closing.md) predicts at most two further marked clicks after a long gap.
Does a gradual rise before that gap help forecast a near ending? An abrupt break or an
annotation boundary could leave useful information in the ninth gap itself without a
directional signal in earlier gaps of the same lengths. We test this specific precursor.

**Opportunity.** At the arrival of click nine, predict whether the row contains
at most two more marked clicks. Use all W01-eligible nine-click prefixes, whether
or not they trigger W01 then or later. Use `closing.py` for the opening screen.
A row without nine clicks or with an ineligible opening offers no decision.
Each row gives one outcome once its annotated span is complete. A row represents
a putative train from one source. Caller identity, recipient, travel time and
continuous coverage are unavailable. A marked end cannot establish silence.

**Prefix comparison.** Let g(j) be the gap ending at click j. The baseline uses
logs of W01 opening pace, elapsed time through click nine, g(9), g(8),
min(g(6), g(7)) and max(g(6), g(7)), plus the W01 indicator g(9) >= 100 ms.
The expanded model adds log(g(7)/g(6)) when g(8) exceeds both earlier gaps,
and zero otherwise. This feature distinguishes an uninterrupted rise from
a dip and rebound under the same recent gap magnitudes. Swapping g(6) and g(7)
only reverses this added feature if the baseline is held fixed. We do not
rerun eligibility or score synthetic prefixes. W01 opening pace may itself
retain some order information. The predicted coefficient is positive.

**Data.** Hersh et al. and the Pacific field teams' [S02 v2](../SOURCES.md#s02-pacific-codas),
`pacific_coda_data.csv`, SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
Use all complete and year-consistent 1978–2017 dates, excluding ledger rows
19264 and 21927–21962 (header 1). No S03 or other view is pooled. Unknown
cross-date overlap, repeat callers and same-day views limit inference.
No separate data license identified. Publish only code, aggregate results
and audit descriptions. Known before scoring: published W01 outcomes, length
and clan splits (#184, #46), #223, #1177, #1356, #1422, #1463, and the open
queue summary (#154, #206, #1291). This tests pre-gap order at a fixed click
beyond an observed-gap baseline, rather than threshold sensitivity, next-gap
timing, whole-call reversal or simulated missed clicks.

**Scoring.** Fit ridge logistic models with penalty 1 on standardized
coefficients, free intercept, training means and population SDs only
(zero SD set to 1), uniform training row weights. Hold out each entire year
in turn. Average log losses in bits within recorded date, then across dates.
Gain is baseline minus expanded loss. Use 9,999 paired date bootstrap draws,
NumPy seed 20261222, with percentile 95% limits on the fixed predictions.
Report pooled and per-date losses, all row losses in a private audit, positive
coefficient folds, ramp coverage by outcome and g(9) trigger, and deletion
of each date and year from the scores. Verify prefix invariance to future
gap changes and independently replay parsing, fits and decisive numbers.

**Decision.** Require at least 30 nonzero order features across 12 dates and
5 years and at least 15 cases per outcome overall. Support requires at least
+0.02 bits per row, a positive lower bootstrap limit and positive gain after
omitting any date or year, and a positive coefficient in at least 75% of folds.
With coverage, an upper limit below +0.02 rules out the prespecified gain
on this comparison. Any other outcome is inconclusive. No tuning or new test.
The resampling interval describes date stability under exchangeability.
Replay with `python3 -IB experiments/w01_prefix_rise.py pacific_coda_data.csv`
and `python3 -IB experiments/w01_prefix_rise_check.py pacific_coda_data.csv`.
