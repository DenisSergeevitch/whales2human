# Does an extra receiver improve a local ranking at the same coverage?

Compare #1641 with and without #1638 sparse timing on the same
competing windows. Neither prior test alone answers whether an
additional sensor helps at equal workload. Keep all 1382 transfer
and 1385 interior queries, true seed masks and clock correction.
The first screen pairs are unused. Both sets have been studied.
No claim of a blind discovery sample.

Fit the frozen SAV likelihood of #1641. Use its per-candidate logit
against outside as a single input to a second conditional logistic
model fit on the original transfer sample. Compare adding two flags
per candidate (early delay available, a sparse peak within 10 ms of
its prediction). No lag changes. Include masked cases in calibration
as in #1641. Standardize on training slots only with unit L2 on
slopes, intercept unpenalized. Compare a separate shifted fit using
predictions 0.5 s later. Compare uncalibrated local ranks as well.

Primary comparison on four additional automatic-only dates. Rank
each file's real multi-seed queries, keep floor(30%), then apply
each file cutoff to masked marks. Require at least 3 percentage
points more correct among issued than calibrated local, positive
gain after omitting each day and more hits than shifted. Require
90% precision, 30% represented recall and <=5% acceptance separately
on outside and masked trials. Show daily counts and a separate
non-quota check at the 70th percentile of real training scores
per model, with the same rule across additional files. Report the
original five dates with whole dates held out for calibration as
a diagnostic only. This is about proxy labels and offline ranks.

## Timing diagnostic after observing the main result

Compare a model with delay availability alone added to local logits.
For an alignment check keep the fitted full model fixed. Rotate the
entire vector of candidate coincidences by a common nonzero number
of query positions within each multi-seed block of the interior
sample. Draw shifts independently per block, leaving singleton
queries fixed. Re-rank the real marks at the same file quotas for
999 draws with RNG seed 1648. Report how many observations can
change. This is a specificity diagnostic. Within-block activity
and ordering can violate exchangeability.
