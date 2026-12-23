# Can the fractional milliseconds identify the Galápagos catalogue?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory audit

Two catalogues may be distinguishable from formatting or acquisition
alone. If so, a classifier separating historical and recent codas could
appear to identify changes in repertoire using an archive shortcut.
Test one fixed rule at click four. Does alignment of the first three
intervals to a 0.1 ms grid identify the older table, even among
openings identical after coarse rounding? A rival is a difference
in typical speed or shape. Here the label is the **archive**. No
speaker, exposure, recipient or change of culture is inferred.

Use only Galápagos rows (loc = GAL) in [Hersh et al. S02 version 2](https://osf.io/download/9hwmj/?version=2),
SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`,
and 2023 dates in [Beguš S03](https://osf.io/download/tgn2u/),
SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.
The archives, several sample rows and their visibly different precision
are known. [#623](https://github.com/DenisSergeevitch/whales2human/pull/623)
tested fourth-gap forecasts and found no identical three-gap openings.
[#201](https://github.com/DenisSergeevitch/whales2human/pull/201)
compared lengths; [#206](https://github.com/DenisSergeevitch/whales2human/pull/206)
raised annotation batches for ending patterns. This is a direct
archive-label test. No grid score or match count inspected yet.

## Fixed audit

Use exact decimal strings as seconds. Require complete ISO dates matching
year and before 2023 in S02. Check (date, grpvar, coda_number) and
(date, codanum) for duplicates in their respective tables. Require
the first three ICIs ≥15 ms within the declared count where supplied.
Never use future clicks or final duration as a signal. For each gap,
take its absolute deviation from the nearest integer multiple of
0.0001 s. Use the median of the three deviations. Guess older for
the smaller median in a mixed pair. Ties earn half credit. No fitting.

Bin the three gaps separately to nearest 20 ms, half to even.
Within each matching three-bin cell compare every S03 row to every
S02 row. For each S03 query average first across its matched older
calls on a given date, then over their dates, then over matched S03
calls within test date and finally over test dates equally. Cells
with no donor abstain. List coverage and contributing dates in both
tables. Estimate uncertainty with 10,000 independent resamples of
dates within each table using NumPy default_rng(626). Draw sorted
older dates with replacement, then sorted recent dates, per replicate.
Use contributing dates only, preserving multiplicity in the means.
Skip a query with no remaining donors and dates with no remaining
query, count empty replicates. Report 2.5 and 97.5 percentiles.
Dates can share protocols and animals. Do not treat pairs as independent.

Compare the same matched pairs by guessing older from larger mean
opening gap, then also its opposite. Report omission of one test date
at a time, a finer 10 ms match, and separate 0.001 s and 0.00001 s
measurement grids under original 20 ms matching. As a negative control,
round all gaps to 1 ms first while preserving the matched pairs and
recompute the grid score. This must produce only ties. Report all tests.

Require ≥50 matched queries on ≥8 recent and ≥8 historical dates.
Otherwise inconclusive. Retire the grid rule at ≤50% accuracy.
Call an archive shortcut demonstrable only at ≥75% primary accuracy,
above both speed guesses, bootstrap lower limit >50%, >50% on every
recent-date omission, and >50% at finer matching with ≥20 queries.
Otherwise inconclusive. Independently check the counts and primary
ranking. Even a strong separation would not locate the responsible
processing step or show that a particular published analysis used it.
