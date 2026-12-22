# Does the length of a spectral run predict a switch at click five?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Use the first four a/i codes in autovpkcodastr to predict whether the
fifth differs from the fourth, conditional on a fifth code. I expect
the number of consecutive identical codes ending at four to add value
beyond the last two letters. The pair itself might be sufficient.
These are archived labels. The extractor may have seen the whole coda,
so this reconstruction cannot establish online availability, caller
identity, echo rejection, hearing or a response by another animal.

Use [Beguš S03 Galápagos](https://osf.io/download/tgn2u/), SHA-256
`7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.
All dates have been studied. [#639](https://github.com/DenisSergeevitch/whales2human/pull/639)
used timing to forecast the fourth code. [#560](https://github.com/DenisSergeevitch/whales2human/pull/560)
tested continuation. Feasibility counts saw 213 and 172 fifth codes
before testing this contrast. Verify unique (date, codanum), require
four initial a/i codes, count unobserved fifth labels separately.
Exclude neither short runs nor mixed prefixes. Fit on the first
12 sorted recording dates, score the last 11.

For each ordered last pair, estimate P(switch) = (switches+1)/(n+2).
For repeated pairs only, refine by exact run length r = 2, 3 or 4
using (switches in cell + 8 times pair estimate)/(cell count + 8).
Changed pairs force r=1 and keep their original probability. Compare
also the pooled add-one rate. Use no final mixed flag or total length.
Score mean Brier loss within day then average days equally. Repeat on
the repeated pairs only. Shuffle run length within test day and pair
999 times with training fixed and count movable cases. Check scores
independently. Give misses, each date, every test-date omission and
95% percentile limits from 10,000 paired test-date bootstrap draws.

Require ≥8 test dates with repeated pairs and ≥20 examples each of
runs of four and repeated pairs with shorter runs on test. With this
support, no primary gain over the pair retires this prediction. To
advance require ≥2% overall relative reduction, lower overall loss
than pooled, positive gain after each date omission and a positive
lower bootstrap limit against the pair, also positive gain among
repeated pairs and lower overall loss than 95% of shuffles. Otherwise
inconclusive. Additional recordings with prefix-only labels would
be needed to test real-time prediction.
