# T-2462 · Do imported coda types cluster across recording dates?

2026-12-29 · @SeiOkami with Codex · Exploratory, registered before scoring

Do five-click codas recorded on nearby dates receive the same historical Galápagos rhythm label more often than codas from distant dates? Unequal annotated counts can make a type easier to rediscover on busy dates. A date-local effect can increase within-date agreement without increasing nearby-date agreement. Persistence predicts higher agreement across nearby dates after preserving within-date clustering. The caller is unidentified and the catalogue provides no recipient or validated within-date clock. The horizon is 1–7 calendar days. This is a retrospective association.

[#2462](https://github.com/DenisSergeevitch/whales2human/pull/2462) used historical templates to study tempo and gap spread. On the same 2023 dates, [#4661](https://github.com/DenisSergeevitch/whales2human/pull/4661) compares same-date versus foreign donors matched on unordered gap values. [#4697](https://github.com/DenisSergeevitch/whales2human/pull/4697) forecasts rhythm from earlier donors. Here the outcome is identical imported type across dates and the rival retains whole date profiles.

## Inputs and selection

Use S02 Pacific v2 SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` and S03 SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`, privately supplied. Reuse #2462's S02 GAL template rule at five clicks. Trim fields and remove trailing `.0` from types. Keep `loc=GAL`, numeric `nclicks=5`, nonmissing date and four finite first ICIs above 0.005 s. Missing tokens, case-insensitive, are empty, NA, N/A, #N/A, NAN, NULL, NOISE and NONE. For each nonmissing type with at least ten rows, average the four natural-log gaps centered within each row. Sensitivity refits excluding S02 years 1992–1993 for catalogue rounding.

In S03 reuse the 23 scored dates from 2023-02-15 through 2023-05-04. Require YYYYMMDD, nonempty codanum and a unique (date, codanum) key. Stop for invalid keys. Keep four contiguous finite gaps of at least 0.015 s and blank ICI5–25. Exclude both members of every same-date pair within 0.002 s at all four positions. Assign the nearest centered-log template by squared Euclidean distance, ties lexicographic. No source rows redistributed.

## Comparisons and decision

From each date with at least five eligible codas sample five from sorted codanum, using Python 3.11+ `random.Random("8301:"+date).sample`. Within each date enumerate ten unordered coda pairs. Between distinct dates enumerate 25 cross-pairs. Average match fractions equally over date pairs, separately for 1–7 and 14+ days. Their difference is primary. Report margins, exclusions, pair denominators and each date's contribution.

For within-date agreement shuffle the pooled labels into the same five slots per date, preserving totals. For the primary statistic shuffle entire profiles across calendar dates. Each null uses 4,999 draws, seeds 8302 and 8303 respectively, resetting labels to lexicographic order and profiles to ascending date before each draw. Pair counts share dates. Use one-sided tails with add-one correction and include ties. Stop inconclusive with fewer than ten dates or ten pairs per distance band. Support requires a primary difference of at least five percentage points, tail at most 0.05 and positive difference after every date omission that leaves both bands represented. Report a failed criterion without inferring equivalence. Repeat with seed prefix 8304 and the rounding sensitivity separately. Date clustering cannot distinguish equipment, annotation or repeated social groups.

Replay `python -I experiments/s03-imported-type-date-concentration/score.py S03.csv S02.csv`. An independent `check.py` takes the same arguments and recomputes counts and null tallies using type frequencies.
