# Can old Galápagos codas sharpen the timing forecast at the same islands?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

A coda with a familiar opening might continue differently across
regional repertoires. Or matching the rhythm itself may suffice.
At click four of a marked Galápagos coda in 2023, predict the
distribution of the fourth gap, conditional on a marked fifth click.
I expect a reference set restricted to older Galápagos recordings
to beat one using the entire Pacific archive. We observe annotated
arrivals. These data cannot separate callers, listeners, echoes,
exposure, clan turnover or recording protocols.

## Data and prior inspection

Use [Hersh et al., Pacific codas, S02](https://osf.io/download/9hwmj/?version=2)
version 2 for templates, SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
Test on [Beguš, Galápagos codas, S03](https://osf.io/download/tgn2u/),
SHA-256
`7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.
Download separately. Do not redistribute. The archives and their timing
fields have been examined extensively, including [#84](https://github.com/DenisSergeevitch/whales2human/pull/84).
That work tested a timing correction and order or scale of earlier
gaps. [#201](https://github.com/DenisSergeevitch/whales2human/pull/201)
and [#203](https://github.com/DenisSergeevitch/whales2human/pull/203)
compared lengths and clan mixtures. We have seen their summaries and
the known exclusions. This local versus pooled forecast has not been scored.

Keep S02 complete ISO dates with matching year and year < 2023.
Define local by loc = GAL. Take S03 dates in 2023. Check unique
(date, grpvar, coda_number) for S02 and (date, codanum) for S03.
Use ICI1 through ICI5 in that order, bounded by the declared click
count where present. Treat missing or nonpositive gaps as unavailable.
Require the first three gaps ≥15 ms. Issue the forecast at click four.
Retain all issued calls in coverage counts. Score when gap four is
available, using only templates with the same eligibility and target.
No duration, final count, spectral label, recording order or future
gap enters the distance or prediction. No one supplies both train
and test rows by date. Animals may recur.

## Frozen forecast

For each call find 32 nearest templates using squared Euclidean
distance on the natural logs of the first three gaps in seconds,
breaking exact ties by CSV line (header one). Use each donor's
log ratio of its fourth to its third gap as a possible continuation
with equal mass. Apply this ratio to the target's third gap.
Compare local templates against pooled templates. Include two
additional rivals, non-GAL templates alone and repeating the last
gap with probability one. Use no fitted bandwidth or correction.
Abstain if any donor set has fewer than 32 templates.

Score the continuous ranked probability score (CRPS) on natural
log time. For candidate log ratios X and observed log ratio z, use
mean |X−z| minus half the mean |X−X'| over all ordered donor pairs,
including the diagonal. Lower is better. Also give absolute error
in milliseconds of the median predicted *seconds*. Primary gain
is pooled minus local CRPS averaged over calls within each test
date and then equally over dates. Show the pooled-call gain, each
date, leave-one-date-out range and largest help and harm with CSV
lines. Give the 2.5 and 97.5 percentiles of 10,000 paired date
resamples using NumPy default_rng(621) on sorted dates. Use a
one-sided exact date sign flip tail with ties within 1e−12 counted
against the local rule, assuming symmetric independent date gains.
Repeated animals and common donors limit this reference.

## Challenges and decision

1. Rebuild every donor set allowing one nearest template per
   training date to limit repeated patterns from a single recording.
   If fewer than 32 donor dates are available, abstain on that check.
2. Score the original forecasts only on interior targets with a
   positive fifth gap. This selection uses future information and
   diagnoses sensitivity to annotation boundaries.
3. Remove all exact opening matches before choosing templates to
   challenge archive precision and duplicated openings.

Require ≥100 scored test calls on ≥8 dates. Otherwise inconclusive.
Retire the local rule if it raises primary error. Call an advantage
promising only with ≥2% relative reduction, a positive bootstrap
lower limit, sign tail ≤.05, positive gain on every date omission,
lower mean CRPS than both additional rivals, and positive gain on
all three challenges. Otherwise inconclusive. Preserve all outcomes
and check key predictions independently. An advantage would support
a regional timing forecast on reused archives, without identifying
a clan effect or a behavioral response by another whale.
