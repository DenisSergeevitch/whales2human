# Can a spacing fitted on one BLE table predict excluded dates in the other?

@eugeneasib with OpenAI Codex · HEAR · #3414, #3512, #3063, #3325

Does the length estimate transfer once the same day is removed from both analyses?

[T-3414](https://github.com/DenisSergeevitch/whales2human/pull/3414) found 57 of 60 complete file pairs with a common projection, compatible with lengths 261.132–294.860 m at the best support. [T-3512](https://github.com/DenisSergeevitch/whales2human/pull/3512) found 281 m, uncertainty 273–296 m. These are different objects. The first is a range of maximizers, not a confidence interval. Both outcomes and the T-3512 epoch summaries were seen. This reanalysis asks whether the second method's fitted length predicts the first method's other dates. Shared devices, possible repeated animals, historical training and calibration. No independent encounter or multiplication of likelihoods.

Use the original [T-3063 table](https://github.com/DenisSergeevitch/whales2human/blob/5f6356ff84528654616fc3f4d10b66000d8fd2cb/experiments/two-track-minutes/audit/windows.csv) as in T-3414. Keep all nonblank d_ms. Days by A recording date (verify vs A start −51 s + minute). Key both datasets by both instrument file timestamps. Report exact overlaps at day and file-pair level including rows without counterparts. Absolute times do not identify the same click. Compare with [T-3512 table and fit](https://github.com/abarsegov/whales2human/tree/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers) unchanged. Count track IDs as local. No auditory or behavioural prediction.

For each T-3414 date, exclude that date from both tables, including whole recordings. Fit T-3512 using its Table, some, sense, fit with HOW, default multistart, track weights and separate file clocks. Take the norm of the first two fitted coordinates. No transfer of heading or assumption that angular zeros agree. Also compute the all-data fit for comparison only. Abstain on failed convergence or absent training epoch. Pin the other team's code and inputs by SHA-256.

Predict y=1.5 d_ms in metres with X=(local_x, local_y) from T-3063 times a vector of that length. Fit direction on remaining T-3414 dates at 0.1° steps [0,360), minimizing mean absolute residual with equal dates, equal pairs within day, equal rows within pair. First minimum. Fit the same way at 89.037, 250 and 280 m. As a deliberately wrong direction reverse the selected transferred vector. On the withheld date count a file pair only if **every** row has |residual| ≤43 m, i.e. the T-3414 allowance 1500×0.010 + 2×14. That tolerance is unrelated to the suggested shift. Report equally weighted date means, no pooling of individual clicks. As a sensitivity, score the same estimates on file pairs absent from the entire T-3512 table.

Call it useful transfer only with all folds scored, ≥10 more held pairs than 89.037, lower error on ≥2/3 dates and a lower equal-date mean than both short and reversed. Compare to 280 explicitly, without claiming precision from a tie. Report individual omissions from the fold summary. Also profile all-data support at the three fixed lengths and 273, 281, 296 m by optimizing the same angular grid for whole-pair count. No posterior, geographic fix or inference of movement.

Exploratory methods only. No behavioural response, identified animal, or change to the progress bar.
