# Does the opening ratio repeat after a long fourth gap?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Intervals g1 through g6 separate the first seven marked clicks of
one coda. At click five, after g4 exceeds 1.5 times the median of
g1, g2, g3, predict ln(g6/g5) by ln(g2/g1). A restart should beat
both steady timing (zero) and repeating the last pre-pause change
ln(g3/g2). A broad distribution of noisy ratios could instead favor
zero. The horizon is two more marked gaps, conditional on both being
available. Neither archive identifies a listener or resolves echoes.
These are timing tests on annotations. No row order is interpreted
as conversational order.

Use [Hersh et al. S02 v2](https://osf.io/download/9hwmj/?version=2)
and separately [Beguš S03](https://osf.io/download/tgn2u/), SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
and `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.
Prior work tested [beat corrections](https://github.com/DenisSergeevitch/whales2human/pull/84)
and [hidden fourth clicks](https://github.com/DenisSergeevitch/whales2human/pull/654).
Here the fourth gap is known at issue time. These dates are reused.
A feasibility count saw 815 and 60 possible continuations before scoring.

Check complete dates and unique (date, grpvar, coda_number) or
(date, codanum) respectively. Respect nclicks where present. Require
four positive finite gaps to test the pause and count missing follow-up
separately. No training or use of final count as a predictor.

Within each archive average absolute log error within dates, then
equally across dates. Compare against the better overall simple
rival, recomputing that choice on each date omission and each of
10,000 paired date bootstrap draws. Report 95% percentile limits.
Repeat eligibility and scoring after rounding each gap to the nearest
millisecond. As a specificity check, pair adjacent scored codas sorted
by pre-pause median within each date (ties by CSV line), dropping
unpaired rows and pairs with larger median >1.2 times the smaller.
Swap opening predictions within each retained pair. Compare genuine
and swapped error with equal date weight on those same rows.
Check source counts and predictions independently and retain misses.

Require at least 30 scored codas on eight dates per archive. With
adequate support, no reduction against the better simple rival in
either archive retires this rule. To advance require ≥5% reduction
in each, positive lower bootstrap limits and positive gain after each
date deletion, on rounded data and against swaps on ≥5 paired dates
per archive. Otherwise inconclusive. A success needs new recordings.
