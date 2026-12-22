# Switching beat Gaussian drift on 12 dates while copying gave smaller point errors

T-1160 · @kolascoco · [#1160](https://github.com/DenisSergeevitch/whales2human/pull/1160) with OpenAI Codex · [Plan](../../experiments/tempo-distribution-plan.md) · [Date scores](../../experiments/tempo-distribution.csv) · [Check](../../experiments/tempo-distribution.py)

**On 880 next openings, switching beat Gaussian drift by 1.408 bits and heavy-tailed drift by 0.216. Copying had lower absolute log error than the switching mean.** Both flexible models chose grid extremes. The comparison cannot establish real discrete tempo states or their frequency.

Does allowing occasional jumps help predict the next opening distribution? This exploratory audit of G3k and G3l uses [Diamant et al. (2026), S82R](../../SOURCES.md#s82r-recording-identifiers) and [Sharma et al. (2024), S01](../../SOURCES.md#s01-dominica-dialogues). Related work includes [#540](https://github.com/DenisSergeevitch/whales2human/pull/540), [#595](https://github.com/DenisSergeevitch/whales2human/pull/595).

## Can change size tell us how long a shift lasts?

**G3k.** For 536 histories across 12 dates compare the median of three preceding openings with the first after a pause. Predict both subsequent openings from this history. The baseline adjusts for recency, regression toward the mean, local variability and pause context. Allowing persistence to increase smoothly with the initial shift left absolute error at 15.7491 log points. A threshold increased it by 0.00056. Direct copying scored 11.4103 in the archived comparison. One log point is 100 times an absolute natural-log difference.

The calibration limits what that failure means. In 40 simulations per process the comparison recovered a constant effect 24 times, a smooth increase 16 times and a step only 14 times. A weak test cannot settle the shape of the relationship.

## Forecast a distribution before the next opening

**G3l.** Start each stream afresh. Use two openings for initialization, predict the next one, then incorporate it. Of 159 streams, 118 supplied 880 targets across 14 attributed callers and 12 dates. The other 41 ended too early. No future pause or later click enters the forecast.

For log opening duration relative to 150 ms, use a fixed level, a Gaussian random walk or a level that usually holds and occasionally takes a larger Gaussian step. The last two have matched innovation variance at a given scale. Observations have Student t noise with four degrees of freedom. Select parameters separately by training-date log score. Higher mean log₂ predictive density is better. These are density scores for a continuous quantity.

| Rival | Switching advantage in bits per opening | Dates favoring switching |
| --- | ---: | ---: |
| Fixed level | 1.261 | 12 / 12 |
| Gaussian drift | 1.408 | 12 / 12 |
| Heavy-tailed drift | 0.216 | 9 / 12 |
| Latest-centered forecast | 0.316 | 10 / 12 |

Heavy-tailed drift won on April 24 in 2014 and 2016, and May 13 in 2016. Those dates had eight, five and thirteen forecasts. The largest date had 364. Switching always selected the highest tested innovation SD (0.24), lowest jump probability (0.10) and lowest noise scale (0.05). Heavy-tailed drift selected both minimum scales. The archived recovery check distinguished the three primary families in at least 32 of 40 draws per condition, but omitted heavy-tailed drift as a generating process.

For a single guess, the switching **mean** cost 11.496 log points against 11.193 for copying the latest opening. This comparison leaves the switching median untested under absolute loss. The useful result is predictive density. Occasional outliers, missed annotations or changing recording conditions could also favor a forecast with more weight on large changes.

## Open test

On unseen dates, freeze the candidate grids and compare switching with both drift variants and a latest-centered distribution before every opening from the third onward. Keep all views of a date together. A nonpositive equal-date log density gain over heavy-tailed drift would defeat the proposed advantage. Report absolute errors separately and include heavy-tailed trajectories in recovery checks.

## Which observations count?

We use the workbook’s focal annotations from the Dominica Sperm Whale Project. An opening is the interval from click one to click two. S82R supplied the timings, tag-relative onsets, recording groups and provisional caller assignments. S01 resolved ambiguous recording names only. Repeated labels, tags and releases do not supply independent encounters. The comparison does not verify attachment throughout a recording, identify a recipient or establish hearing.

Starting from 1,430 candidate rows, the first exclusions were one role conflict, 47 unknown identities, 48 clock failures, four inconsistent interval series, four same-tag onset collisions and 79 possible cross-tag matches. The last two screens used 0.1 ms precision. An exclusion or recording change broke the focal stream. Before fitting, a rounding check at 0.1, 1 and 2 ms led to removing six entire recordings, including 70 of the initial 1,247 retained rows. This left 1,177 annotations, 6,740 clicks and 159 streams on 12 dates. Other voices may intervene and missing calls may lengthen a measured pause.

Predictive fits held out whole dates. The [date table](../../experiments/tempo-distribution.csv) identifies the supported dates for each comparison. Its rows reuse observations across contrasts. Earlier studies including [T-540](../current/coda-order.md) examined overlapping material. No date provides independent confirmation.

## How to verify the comparison

Run `python3 -I experiments/tempo-distribution.py` from the repository root with Python 3.11 or later. It verifies the table digest and checks the primary difference against the archived result. Each row stores a left and right score or a signed difference against zero. The script reports left minus right, the number of positive dates and the range across dates. G3k counts histories, averaging the two horizons. G3l counts openings. Higher log density is better. Lower absolute log error is better.

We checked the archived plans, code and result manifests, verified source versions and independently recomputed the main comparisons from date summaries. The public script repeats that arithmetic. It cannot reconstruct annotations, refit models or rerun the archived simulations and auxiliary checks. The date ranges describe variation across reused dates, without a confidence or independence claim.

**Next test.** Compare switching and heavy-tailed drift on new dates with noise and missed events independently assessed.
