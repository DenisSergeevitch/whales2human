# Do ordered coda patterns help recover a deliberately missing interior click?

**T-3959 · Operational recovery supported on reused annotations, exploratory.** [PR #3959](https://github.com/DenisSergeevitch/whales2human/pull/3959) · @hey-dmitri with OpenAI Codex. [Frozen plan](../../experiments/coda-interior-erasure/plan.md), commit `47b5ff1dc1771df6718dacfa529f22153a378b18` · [replay](../../experiments/coda-interior-erasure/README.md) · [results](../../experiments/coda-interior-erasure/result.json) · [independent check](../../experiments/coda-interior-erasure/check.json).

## Distinguishing structure from gap inventory

T-2698 found two genuinely missed marks in S01, and [T-3564](noise-shortening.md) tested masking as an explanation for duration differences. W01 concerns forecasting endings. Here we deliberately erase one interior mark **with known endpoints and known one-click loss** from each eligible archived coda. We compare splitting the largest gap equally with a nearest-template dictionary of same-length codas from other calendar years. A second dictionary permutes each training coda's gap order while preserving its gap inventory, count and duration. If ordered patterns supply useful constraints beyond gap inventory and regular spacing, the ordered model should reconstruct a lost mark more closely.

This is retrospective recoverability, not a whale perceptual experiment. Neither the identity of a receiving animal nor a response is known.

## Frozen comparison

S01 [DominicaCodas.csv](../../SOURCES.md#s01-dominica-dialogues), original researchers Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, DSWP collection/annotations and CETI curation. 8,719 rows → 4,930 unique historical keys → 4,541 with valid dates, 4–10 clicks, gaps >=15 ms and no NOISE label. Original calendar years represented: 2005, 2007, 2008, 2009, 2010, 2011, 2012. Same historical archive as prior analyses, no claimed new encounters. One fixed hash-selected interior click per coda, all same-date observations held out together by calendar year; training years only for the dictionary. No known identity, type label or future lost position in decoder features. The endpoints and count of missing clicks are given.

| Equal-year metric | Regular interpolation | Ordered dictionary | Shuffled-order dictionary |
| --- | ---: | ---: | ---: |
| MAE (% total coda duration) | 7.7785 | 2.0199 | 8.2497 |
| MAE (ms) | 74.34 | 15.83 | 70.89 |
| Correct missing-gap location | 90.91% | 98.91% | 90.05% |
| Within 5% of total duration | 75.92% | 96.16% | 74.11% |

Ordered gain over interpolation **74.03%** of normalized MAE, 5.759 percentage points (descriptive 95% resampled-year interval 2.632 to 8.691 points). Over shuffled dictionary **75.52%**, 6.230 points (3.329 to 8.914). All frozen support and improvement gates pass; 6/7 years improve, minimum gain leaving any one year out 4.806 points. Seven clustered years means bootstrap precision remains limited.

| Held-out year | Codas | Interpolation MAE (% duration) | Ordered | Shuffled |
| --- | ---: | ---: | ---: | ---: |
| 2005 | 369 | 14.270 | 2.796 | 14.289 |
| 2007 | 39 | 11.302 | 1.192 | 10.424 |
| 2008 | 986 | 8.269 | 2.047 | 9.130 |
| 2009 | 291 | 8.916 | 2.136 | 9.598 |
| 2010 | 2353 | 9.800 | 4.326 | 11.313 |
| 2011 | 107 | 0.451 | 0.811 | 1.019 |
| 2012 | 396 | 1.442 | 0.830 | 1.975 |

2011 is a counterexample: interpolation is better. Leave-known-unit-out (11 catalogue units; same archive, not independent field replication) yields 7.314% → 3.163% normalized MAE (56.75% gain), vs 9.293% shuffled; 10/11 units improve. The independent scalar implementation enumerated 20 preselected year/count strata, checked all year counts and means from the full private case table; max error difference 2.22e-16, zero location disagreements. The [full scores](../../experiments/coda-interior-erasure/result.json) break down errors by click count and position.

## Post-score corrections and falsification

The frozen plan's numeric key screen 1..4930 is correct, but it described the years as 2005–2010. The keys actually include 2011 and 2012. No primary rule changed; explicitly restricting to the described years leaves 4,038 codas / five years and 75.99% gain (77.19% vs shuffled). Excluding all full absolute gap vectors that match across train/test years at 1 ns rounding removes zero training rows; result unchanged. [Sensitivity replay](../../experiments/coda-interior-erasure/sensitivity.json). Neither check establishes independence of individual animals or confirms absence of other forms of duplicate/annotation bias.

## What it means, and does not mean

Ordered motifs make this artificial reconstruction task easier. It does **not** show that sperm whales deliberately build an error-correcting code, recognize a damaged coda, or use these intervals to communicate meaning. A stereotyped repertoire, segmentation/annotation practices, learned templates and stable clan/unit habits are sufficient rival explanations. The baseline already guesses the erased gap correctly on about 91% of cases; comparison tells how well internal timing can be recovered given a strong artificial oracle (exactly one interior deletion, known endpoints/count). More difficult real missingness, unknown click count, masking, false marks, reverberation, incomplete endpoints and different populations are untested. No stage progression.

Next decisive test: independently labelled source-path and complete waveform codas on new recording encounters/populations, then simulate measured field masking without telling decoder how many clicks are lost. Compare equal-complexity ordered and unordered generative models against true missing/extra-mark recovery. Test actual receiver perception only through approved independent field evidence.
