# GAL-SST · Adding recent sea temperature worsened predictions of coda length distributions

21 December 2026 · @yes-i-like-pina-coladas with Codex · Exploratory reanalysis of [Hersh et al.](../../SOURCES.md#s02-pacific-codas) and [NOAA OISST](../../SOURCES.md#gal-oisst)

**Adding the preceding three days’ sea surface temperature anomaly raised mean squared prediction error by 3.90%.** It helped in three of seven omitted survey years. Six of seven fitted temperature slopes pointed opposite to our prediction. Both the average error and the median slope failed the [decision rule](../../experiments/galapagos-ocean/PROMPT.md).

The question was whether two days with similar ocean conditions also had a similar mix of short and long sperm whale click sequences, called codas. We compared days within the same assigned clan and survey year. This test cannot tell us what an individual communicated or whether the environment affects other aspects of its calls.

![Percentage reduction in held-out mean squared error for each year. The largest increases in error were 31.96% in 2013 and 19.06% in 1987.](../../experiments/galapagos-ocean/results/gains.svg)

## A counterexample from 1999

On 13 March, **72 of 79** Slow-Increasing clan codas had three clicks. On 6 April, **none of 59** did. The recording positions were 3.52 km apart. The prior temperature anomalies were +0.829 °C and +0.750 °C relative to local seasonal norms.

![Two days of coda lengths from the same assigned clan. Three-click sequences dominated in March. Four-click sequences were most common in April.](../../experiments/galapagos-ocean/results/example.svg)

This was the largest miss for both models, selected after scoring. On a scale from 0 for identical distributions to 1 for no shared lengths, the observed difference was 0.808. The baseline predicted 0.116 and the temperature model predicted 0.114. The days were 24 days apart and the individual whales are unknown. Nine comparisons involving 13 March accounted for 86.6% of the temperature model’s 1999 squared error. Removing **all of 1999** and refitting still raised error by 3.91%.

**Context added after scoring in [#686](https://github.com/DenisSergeevitch/whales2human/pull/686).** The [corrected photo-ID workbook](../../experiments/galapagos-ocean/context/SOURCES.md#gal-photo) lists unit T on all ten linked 1999 days. It records 25 photo-identifications on 13 March and just two on 6 April. The matching key is a date in the same region. The [coverage audit](../../experiments/galapagos-ocean/context/) cannot establish that the same animals called or that both samples represent the same group. These records do not explain the error.

The reverse also occurred. For the Regular clan on 23 February and 14 April 1985 the anomalies differed by 3.11 °C, the widest gap in this sample, yet the observed distance was only 0.022. The largest *increase* in squared error from adding temperature occurred on 13 and 16 February 2013. The models predicted 0.088 and 0.034 against an observed 0.245. [All 338 estimates and errors](../../experiments/galapagos-ocean/results/predictions.csv)

## How we tested it

Of 24,237 Pacific codas, 10,959 came from the Galápagos. We excluded one inconsistent year, 54 records predating coverage and 306 lacking a clan. All 103 remaining dates had usable ocean data and at least 20 codas. Requiring five dates per clan and year removed 28 dates and 2,671 codas. The [linked sample](../../experiments/galapagos-ocean/README.md#data-and-coverage) contains **7,927 codas across 75 days, five clans and eight clan-year groups**. The 338 pairs reuse days. Seven survey years carry the comparison, and the same whales could recur.

We measured squared Hellinger distance between each day’s shares of 2 through 9 and 10+ click sequences. The baseline used distance, days apart, latitude and longitude differences, seasonal timing and sample sizes. The second model added the absolute difference in three-day mean temperature anomaly at the recording sites. Each model trained on six years and predicted the remaining year. Each year had equal weight, divided equally between its clans and then between their pairs. The [initial plan](https://github.com/yes-i-like-pina-coladas/whales2human/commit/a034838a7877f6ef74103b90bbfbfebf196ae3fb) and [implementation choices](https://github.com/yes-i-like-pina-coladas/whales2human/commit/8e688f594ca08d5a9236af7123fb07df6d392e6e) preceded scoring.

Mean squared error rose from **0.00955363 to 0.00992586**. The baseline minus extended loss was −0.00037223. The median fitted slope was −0.01787 distance units per °C. These are associations across recorded samples. The negative coefficient does not establish a biological effect in the opposite direction. [Fold sizes, losses and slopes](../../experiments/galapagos-ocean/results/scores.csv)

## What could overturn this result?

- **Year dependence.** After deleting each year in turn and rerunning the whole comparison, gains ranged from −0.00062110 to +0.00007028. Only omitting 1987 improved prediction (+0.70%), and the median slope stayed negative in that run. This range shows sensitivity to the choice of years.
- **Timing.** Reassigning the anomaly series by circular shifts within each clan-year gave 1,999 higher gains, zero lower gains and zero ties. The planned upper-tail diagnostic was 1.000. Even the least successful shift had a gain of −0.00029955. Dates are irregular and shifting breaks links to geography. This ranking cannot establish an inverse effect or a probability that the hypothesis is false.
- **Time controls.** Using the single day seven days earlier raised error by 3.49%. Using the single day seven days later reduced it by 2.79% in aggregate, with improvement in five years. A future measurement can track persistent conditions or sampling patterns. The windows differ in length, so this cannot establish that whales anticipate ocean changes.
- **Geography and repeats.** Anomaly differences correlated with distance (weighted Pearson r = 0.30) and days apart (r = 0.42). The correlations with the log-transformed measures were 0.26 and 0.50. Adding nonlinear spatial terms still raised error by 3.53%. Collapsing six repeated interval vectors raised it by 3.90% relative to the corresponding baseline.
- **Clan dependence.** Excluding the Regular clan improved the average by 1.40% in just four remaining years. Only two improved and the median slope was negative. This reduced sample is descriptive.

[Checks and refits](../../experiments/galapagos-ocean/results/comparisons.csv) · [Every sensitivity fold](../../experiments/galapagos-ocean/results/sensitivity_folds.csv) · [Shift diagnostics](../../experiments/galapagos-ocean/results/diagnostics.json) · [Reproduce the study](../../experiments/galapagos-ocean/README.md#reproduce-from-the-repository-root)

## What remains open

The specific three-day surface anomaly model failed. These temperatures describe an approximately 83 km neighbourhood around each recording position. We do not know the whales’ previous locations, local conditions at dive depth, prey density or who produced each coda. Clan assignments also draw on vocal repertoires.

**A follow-up hypothesis** is that changes in the mix of speakers and social activities account for more of the day-to-day variation than surface temperature does. The 1999 contrast motivates this question without settling it. A useful test needs new encounters with repeated photo-identified groups, independently attributed calls, consistent recording effort, activity labels and simultaneous depth and prey data. Compare the same identified whales across conditions, then test on separate encounters. To investigate meaning, also track recipients before and after each call. These seven years have been examined and cannot serve as fresh confirmation.
