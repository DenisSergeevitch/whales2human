# T-2462 · Imported Galápagos coda types cluster across nearby dates

2026-12-29 · @SeiOkami with Codex · [#4939](https://github.com/DenisSergeevitch/whales2human/pull/4939) · Exploratory

Among annotated five-click Galápagos codas, the same imported rhythm type occurred in **248/775 pairs (32.00%)** across dates 1–7 days apart and **289/1,500 (19.27%)** across dates at least 14 days apart. The difference was **12.73 percentage points** on 31 nearby and 60 distant date pairs. Each of the 14 dates supplied the same number of codas. Shuffling intact date profiles gave a mean difference of −0.08 points and a one-sided tail of 105/5,000 including the add-one correction.

[Plan and input digests](../../experiments/s03-imported-type-date-concentration/plan.md) · [Frozen plan revision](https://github.com/SeiOkami/whales2human/blob/7b2bc73ab7ea3296bb43fac7998af72186acc367/experiments/s03-imported-type-date-concentration/plan.md) · [Replay](../../experiments/README.md#t-2462--imported-types-across-galápagos-dates)

## Comparison

The reused [S03 catalogue](../../SOURCES.md#s03-galapagos-codas) includes 687 annotated codas on 23 dates. The screen retained 174. It rejected 207 with a populated interval after the fourth, 302 without four parseable initial gaps, two with a short or invalid initial gap, and two possible repeats. Fourteen dates met the five-coda minimum. The primary draw used 70 codas and 14 candidate templates derived from the Hersh et al. [S02 Pacific v2 GAL reference](../../SOURCES.md#s02-pacific-codas). Template assignments reflect similarity of the timed gaps within a coda and do not require within-day order.

Same-date agreement was 58/140 (41.43%). With the same five slots per date and the observed type totals, the exact expected agreement was 24.64%. The shuffled-label tail was 1/5,000. The cross-date comparison kept each five-coda profile intact, so ordinary within-date concentration remained available under its null.

Removing any single date left the primary difference between +9.15 and +18.77 points. A second fixed draw gave +12.20 points (91/5,000 tail). Refitting historical templates without 1992–1993 reproduced the primary counts and tail. The independent implementation recovered exact counts and tail numerators with explicit comparisons of coda pairs.

## Limit

The registered criterion was met on previously studied dates. The date pairs share observations, and the permutation tail uses exchangeability of whole profiles under its null. Equal annotation counts address opportunity among the selected codas. Actual recording effort, equipment, sea conditions, group continuity and annotation practice can still vary with calendar distance. [T-3798](../../theories/failed/galapagos-clock.md) documents the clock gap. The result provides a reason to compare repeated, effort-matched recording sessions with verified clocks, channel metadata and independently identified groups.
