# Does an earlier median protect the next BLE file?

Post hoc stress test after [lagbias](id-lagbias.md). We know the
five original file thresholds and strongest masked correlations and
the perfect 120 retained natural calls. Weakrecover and lagbias
selected a fixed half within file. Neither comparison is prospective.
Here only the cutoff is chronological. All scores, event detection
and automatic labels remain retrospective.

- Read the frozen natural and masked tables. Use only file chronology,
  timing-call availability and winner correlation to construct cutoffs.
  Fix one cutoff per A file before labels. Compare all strictly earlier
  A files, including earlier on that day, with strictly earlier UTC
  dates only. Confirm previous paired files have finished on both
  clocks. Take the median of all prior natural timing calls pooled per
  mark. Admit scores at or above the median. Never use masked scores,
  correctness, seed labels or current-file statistics for calibration.
- Require at least two subsequent dates and ten masked timing calls
  with available history for each rule. With no history refuse all
  and tabulate separately. No threshold tuning or other variants.
- Apply the same cutoff to represented, outsider and masked cases.
  Show existing timing refusals, lost calls from cold starts and
  cutoff refusals. Compare with the frozen within-file floor-half
  on identical supported files and separately show full coverage.
  Give correct and wrong represented, outsider and masked calls by
  date and file, hits gained and lost, both versus within-file and
  raw timing. Any wrong assignment among retained calls falsifies
  perfect rejection in that scenario. Do not equate markers with
  independently verified sources or infer a deployment error rate.
