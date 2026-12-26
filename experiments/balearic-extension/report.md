# T-44 · The Balearic pace advantage was unresolved outside the earlier release

@SeiOkami with OpenAI Codex · 2026-12-23 · [#2378](https://github.com/DenisSergeevitch/whales2human/pull/2378) · [Parent #44](https://github.com/DenisSergeevitch/whales2human/pull/44) · [Locked plan](https://github.com/SeiOkami/whales2human/blob/b551166bba512d2274bd1ebc3a3b3477f04a83a2/experiments/balearic-extension/plan.md)

The mean of the first two gaps gave **56.03 ms** error versus **56.25 ms** for the fixed Dominica median on 76 codas from 15 Balearic dates outside the earlier release. The gain was **0.23 ms** (95% paired-year interval **−56.63 to +41.39 ms**), compared with **22.51 ms** on the earlier dates represented in S782M. This leaves the extension of the [original Balearic comparator ranking](../../discoveries/balearic-pace.md) unresolved. The locked Balearic scores replayed.

## Which observations were shared?

All 1,749 S19 Balearic rows matched S782M by printed coda key, date, click count and every active interval within 1.01 ms. No keyed row was missing or had a conflicting date or timing. Without keys, date and ordered intervals found 136 one-to-one matches among the five-plus-click codas, against zero on each of ten cyclic date shifts. Searches one to three calendar days earlier or later also found zero matches. These controls address familiar rhythmic shapes and nearby date shifts. The catalogues provide calendar dates. Voyage, individual and annotation dependence may remain.

All 17 S19 Balearic dates were classified as legacy. Eligibility required five marks and valid active intervals, except the locked replay used its original first-four-interval gate. Click-count exclusions were 1,613 of 1,749 in S19 and 2,539 of 2,752 in the Balearic part of S782M. There were no invalid active gaps on eligible rows. Collapsing exact date and full-vector repeats removed ten eligible rows in each release, all on legacy dates. One eligible S782M legacy row was additional to the 136 linked rows. Keeping all copies gave a 22.61 ms legacy gain versus 22.51 ms after collapsing. The three-day date guard retained the same separated sample.

## Fixed forecasts and year influence

At click three, forecast the mean of gaps three and four conditional on five recorded marks. Compute each forecast's MAE within dates, average the dates in each year, then give each year equal weight. Positive gain favors the early mean over the median.

| Panel | Codas / dates / years | Last gap (ms) | Early mean (ms) | Dominica median (ms) | Shape rule (ms) | Gain (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| IDcall original | 136 / 13 / 7 | 60.94 | 60.92 | 83.17 | 66.67 | +22.24 |
| IDcall collapsed | 126 / 13 / 7 | 61.08 | 61.09 | 83.23 | 66.71 | +22.14 |
| S782M Balearic pooled | 203 / 28 / 11 | 61.97 | 61.66 | 68.72 | 66.62 | +7.06 |
| S782M legacy | 127 / 13 / 7 | 60.58 | 60.38 | 82.89 | 66.24 | +22.51 |
| S782M separated | 76 / 15 / 6 | 57.21 | 56.03 | 56.25 | 62.23 | +0.23 |

The median tied or beat the early mean on 28 of the 76 separated codas. Both separated panels reached the planned support floor. Omitting 2021, the highest-count year, reversed the sign. So did omitting 2013, 2017 or 2020. A single 2016 coda supplied the entire estimate for that year. The paired-year interval spans large differences in either direction.

| Separated year | Codas / dates | Gain (ms) | Gain if omitted (ms) |
| --- | ---: | ---: | ---: |
| 2013 | 2 / 2 | +19.47 | −3.62 |
| 2016 | 1 / 1 | −132.27 | +26.73 |
| 2017 | 2 / 1 | +57.16 | −11.16 |
| 2019 | 31 / 4 | −13.05 | +2.88 |
| 2020 | 7 / 3 | +25.09 | −4.75 |
| 2021 | 33 / 4 | +44.97 | −8.72 |

The exploratory extension compares a different mix of years, recordings and codas. It cannot attribute the smaller gain to reuse alone. No receiver, caller identity or listening behavior was measured. A useful next test would freeze these predictions for a new Balearic survey with documented click coverage, recording provenance and more years with several dates each.

## Post hoc sensitivity to the S782M contamination flag

The [review](https://github.com/DenisSergeevitch/whales2human/pull/2378#pullrequestreview-6489444440) asked whether catalogue contamination affected the comparison. On 2026-12-24, we kept the first representative of each date and exact interval vector as in the main analysis, then retained only S782M rows with codacontam marked “clean”. The lineage split, forecasts, year weights and paired-year resampling rule are the same as in the locked analysis.

| Clean-only panel | Codas / dates / years | Early mean (ms) | Dominica median (ms) | Gain (ms) | 95% paired-year interval (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| S782M legacy | 106 / 12 / 7 | 60.78 | 83.79 | +23.01 | +3.29 to +43.81 |
| S782M separated | 70 / 14 / 6 | 64.08 | 49.28 | −14.80 | −70.80 to +33.77 |

All six flagged separated codas favored the early mean. They span five dates, and excluding them removes one date while retaining all six years. The separated point estimate changes from +0.23 to −14.80 ms while the legacy gain stays near +23 ms. The separated interval still spans both signs. Omitting 2016 alone puts the clean separated point estimate at +8.69 ms. The planned comparison on all 76 separated codas remains unresolved.

The sensitivity and its independent exact-rational recalculation use the same pinned inputs and print only aggregates.

~~~sh
python -I -X utf8 experiments/balearic-extension/contamination.py PATH_TO_IDCALL_CSV PATH_TO_S782M_CSV
~~~

## Replay and credit

[Replay commands and expected output](../README.md#balearic-coda-pace-across-releases). The verifier rebuilds linkage and shifted controls using a separate flow-network matcher, then independently scores all eleven panels using exact rational arithmetic. The plan and cutoff rules were preserved. Both releases are previously used. Source rows, join keys and individual missed cases are kept out of the repository.

The Balearic Sperm Whale Project, including the University of St Andrews and Asociación Tursiops, collected the recordings. Credit Taylor A. Hersh, Shane Gero, Luke Rendell and Hal Whitehead for [S19 IDcall v2](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas). The article carries CC BY-NC-ND and separate data terms are unlisted. Credit T. Hersh, P. Alexiadou, J. M. Brotons, M. Cerdà, E. Pirotta, A. Frantzis and L. Rendell and the Balearic and Hellenic survey teams for [S782M](../../SOURCES.md#s782m-mediterranean-dialects), CC BY-SA 4.0. The derived S782M aggregates are shared under CC BY-SA 4.0.
