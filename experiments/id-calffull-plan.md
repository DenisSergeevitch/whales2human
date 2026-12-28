# Link the pooled labels to the historical rhythm test

Local exploratory replay for @alitsvin by Codex. The local calfset
study (plan 2b0b93c68, result 99f8518fe) already scored all possible
zero-ID rows and bounded errors. [#1950](caller-truth-screen.md)
joined the same archive, without measuring false names. This links
the two analyses on reused 2005 and 2007–10 encounters. No independent
data, age, listener, behavioral forecast or personal identification.

Use only hash-verified [S24G and S01](gero2016_identity_load.py).
Convert Excel serial dates from 1899-12-30. Join on date, click count,
length and ICI1–9 rounded to four decimals as in corrected #1950.
Check multiplicities and one-to-one capacity. Within each key consider
every distinct subset of S01 lines of size equal to the pooled-row
count, leaving capacity for other rows. Primary cases are pooled
6070/6068 matched to S01 zero, expected 146. Keep 14 already pooled
S01 calls separate. For ambiguous keys report min/max additive counts
over feasible subsets. Do not select by name, unit, type or success.
Check unit F and typed versus noise status explicitly before comparing
with the prior conditional bounds.

Freeze [#1275](caller-by-type/plan.md) as in calfset. Use S01 type,
same click count, alphabetic one-letter unit, nonempty non-noise type,
3–10 clicks, positive duration and gaps. Drop all copies of equal
gap tuples on one date. At final click train on strictly earlier dates,
only four-digit nonzero non-9999 S01 names with at least two days in
that type and length. No pooled or zero-ID training, no within-day
updates. Mean log-gap vectors within day then across days by ID.
Pick nearest Euclidean and compare highest eligible coda count.
Split ties within 1e-10 equally, abstain with fewer than two names or
invalid query. Every name outside the pair fails safe rejection.
Report wrong names for each of 6070 and 6068, their rowwise extrema,
and wrong adult-labelled suggestions (A in the [figure check](gero2016-paper-check-output.txt)).
Compare to calfset bounds for 146, including the paired adult-count
difference. Show dates, types, first observed day and leave-one-date-out
difference holding history fixed. On unambiguous date/type/click cells,
compare eligible named S01 controls with pooled calls using the same
models and wrong-adult score, weighting cells by pooled query counts
on shared issued support. Name availability differs, so this is
descriptive. If no verified workbook is available, retain prior bounds.
Run ../inputs/env/bin/python -IB experiments/id_calffull.py ../inputs
