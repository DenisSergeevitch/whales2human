# Do spectra improve agreement with the next period's Adriatic labels?

27 December 2026 · @eugeneasib with OpenAI Codex · exploratory follow-up to [T-3864](https://github.com/DenisSergeevitch/whales2human/pull/3864) and [T-3865](https://github.com/DenisSergeevitch/whales2human/pull/3865).

The same station supplies all three periods of [Constaratas et al.](https://doi.org/10.18710/38HOYX). The [paper](https://doi.org/10.1111/mms.13204) describes manual review using timing and spectral information. Predict agreement with those decisions. No species ground truth, new geography or listener response. Periods 01–02 have already supplied time and annotation counts and timing-screen results. We inspected array layouts and read sample columns for transport checks there. No period 03 scores or feature exploration.

## Lock before sampling

Reuse T-3864 at 1.5 s, including unlabelled detections, exact MTT matches, three or more votes, 80% coverage, unanimity and grouping days connected across midnight. Primary panel requires agreement across all four policies. Repeat selection, fitting and testing under each policy alone. Report denominator, eligible runs, available day groups and selections per class and period. To limit range requests into large TPWS files, retain up to 20 groups per class per period in ascending SHA-256 order of ASCII period|group (integer period and ISO group date). Within each select one run by the same hash of period|group|start with zero-based sorted start. Each group gets one vote within each species. The class and day define the sample only.

Map the first detection to its original column before sorting. Require unique finite MTT, exact joins, equal MTT, MSP and MPP counts, identical frequency grid, finite nonconstant spectra and finite levels, same column times on reread, and at least two groups per species in each development period. Verify the development selections by an independent group reduction. Any unresolved failure keeps 03 closed. Check for conflicting reserves before access. Only then run the frozen procedure once on 03 (annotation 206694, TPWS 206692). Abort on missing classes or broken alignment. Report the failed attempt without replacing observations.

## Endpoint

Train on 01 and 02 together. Use log median interclick interval and population coefficient of variation of intervals. Add the index of the largest of 179 MSP bins (first maximum), then add MPP separately to the enlarged model. Compare squared Euclidean distances to class means after scaling by pooled training population standard deviations (one for constants), ties to code 1. Exclude file, time, label provenance and run identity. Identical coverage per model.

Report per-species recall and mean of recalls. Predict at least 0.05 absolute gain from MSP on stable runs, positive after every test group omission, positive under each label policy and a positive lower endpoint of the paired 95% percentile interval. Resample whole test groups 10,000 times with replacement (NumPy default_rng 157 restarted per panel), retaining both species together and counting draws missing either. No interval if either class has fewer than two groups. This interval conditions on the fit and selected runs. MPP is secondary and cannot rescue a miss. Check predictions by a separate linear discriminant calculation. No tuning, threshold search or substitution after 03.
