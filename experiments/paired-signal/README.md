# Can another tag’s sound improve a forecast after both whales’ earlier movements?

**The recent feeding-buzz flag failed to improve the main forecast in any of seven held-out deployment groups.** Adding the mark to the two movement histories alone raised mean squared error by 0.461%. Adding it after recent acoustic activity and the target's own mark raised error by 0.323%. Using only movement before either recent buzz gave the same direction of change. Results refer to the prespecified model and time scale.

**A response to an independently identified social coda remains unresolved.** There were only 12 eligible directional minutes with a coda mark in Norway. Ten are on one pair. No analysis here localizes a caller or confirms that B heard the sound. An annotated feeding buzz accompanies prey pursuit. Its predictive value cannot answer a question about coda meaning.

T01 · [#5823](https://github.com/DenisSergeevitch/whales2human/pull/5823) · 2 January 2027 · @Billibonk with OpenAI Codex. Exploratory. Codex wrote the study and a separate binary reader and solver. No human review, new sample or independent biological replication. All scores were known before the [first public commit](https://github.com/Billibonk/whales2human/blob/6c1d799018b9ddda5261dc71f31aef7c9355cc00/experiments/paired-signal/PLAN.md).

[Decision and power](https://github.com/Billibonk/whales2human/blob/6c1d799018b9ddda5261dc71f31aef7c9355cc00/experiments/paired-signal/PLAN.md#what-could-this-study-detect) · [Failed rule](../../theories/failed/paired-signal.md) · [Replay and provenance](#replay-and-provenance)

## What was predicted

At each eligible minute on tag B, predict **how much the next minute's vertical speed differs from its last measured speed**. For example, 40 m down in the previous minute followed by 10 m down gives a 30 m/min change. The direction of the adjustment is not scored. A is the other tag. Both directions contribute to the same fit and receive separate diagnostic scores, and both directions from each deployment stay together. The key input is whether the audit recorded a completed feeding buzz on A in the interval ending 20 seconds before the forecast and beginning one minute earlier. A missing mark never implies silence. All event times refer to annotations, without a measured arrival time at B.

The [first plan](PLAN.md) focused on duration among positively marked moments. After its score, the [event comparison](EVENT-PLAN.md) addressed whether the mark itself adds information. The [pre-cue challenge](BEFORE.md) tested whether earlier movement already contained a response. These are nested, correlated questions on the same recordings. The event supplement fixes the primary flag comparison. The first plan fixes the separate duration comparison.

For each comparison we excluded the entire target deployment group from training and estimated coefficients on all other eligible groups with equal weight per group. Standardization and model fitting use training observations only. Minute windows overlap, training samples overlap across folds and animals could recur. The unit for comparison is a whole group. The held-group calculation measures transfer, including training on later years. The distinct earlier-years comparison uses only pre-2019 training. We report changes in loss as 100 × (1 − augmented MSE / baseline MSE), after averaging within group and then equally across groups. Positive means lower error. The practical floor was 2%.

## Does a marked event help?

The movement baseline M includes five one-minute increments on each tag, recent changes in speed, current depths and joint movement. H adds older acoustic history on both. The baseline H+B also knows B's recent mark. The two depth observations at issue are the last native points available under the clock rule, without interpolation. B's pressure runs to issue and A's stops at the last native start at or before the 20 s guard. Both must be at least 100 m deep at those samples. [Full timing and eligibility](SCHEMA.md).

| Comparison on the same 3,578 opportunities | RMSE before → after, m/min | MSE gain | Groups improved |
| --- | ---: | ---: | ---: |
| M plus the other tag A's recent mark | 24.314 → 24.370 | −0.461% | 1/7 |
| H plus B's own recent mark | 24.041 → 23.983 | +0.478% | 4/7 |
| H plus A's recent mark | 24.041 → 24.081 | −0.333% | 0/7 |
| H+B plus A's recent mark | 23.983 → 24.022 | **−0.323%** | **0/7** |
| H+B plus A's older mark | 23.983 → 23.986 | −0.019% | 2/7 |

The model can use some information on B's own tag, although its small gain is also below the practical floor. On 1,408 occasions A had a recent mark, and on 1,392 B did. These groups can overlap. A missed annotation, a shared prey layer or a recording difference could affect the forecasts. A small negative increment in prediction accuracy does not mean sound changes behavior in a harmful direction.

| Group | B minute forecasts | A flag given H+B | B's own flag given H | A flag with earlier movement cutoff |
| --- | ---: | ---: | ---: | ---: |
| 2005 199 | 350 | −0.416% | −0.311% | −0.081% |
| 2017 182 | 242 | −0.482% | +1.368% | −0.015% |
| 2017 186 | 678 | −0.553% | +1.981% | −0.004% |
| 2019 241 | 1,166 | −0.099% | +0.987% | −0.002% |
| 2019 244/245 | 453 | −0.165% | +0.430% | −0.275% |
| 2019 254/255 | 334 | −0.244% | −0.955% | −0.026% |
| 2019 259 | 355 | −0.472% | −0.809% | −0.210% |

Each row counts the original event comparison. The earlier cutoff changes the eligibility set. The generated files `events.json` and `before.json` include the predictions' mean squared errors for each recipient direction.

### How could this fail?

- **One group drives the result.** Leaving one held group out of the average of fixed scores gives −0.385% through −0.290%. Pooling minutes instead gives −0.261%. These are diagnostics, not confidence bounds. The two readers agree on all keys and primary errors.
- **Timing or missing labels hide a benefit.** Moving all A times by −20 or +20 s gives −0.065% or −0.156%. Waiting 40 s gives −0.160%. Removing the 244 and 254 groups affected by known minute-label problems gives −0.604%. Positive events were taken from the interval audit throughout. Before the first flagged disturbance only four groups qualified. We abstained as planned. Earlier exposure and shared environment remain possible.
- **Adjustment for movement after the cue.** In [the final diagnostic](BEFORE.md) both pressure histories end at or before three minutes before issue, at least 35.34 s before the earliest qualifying annotated start relative to this cutoff. The baseline speed comes from before that cutoff too. The 3,545 forecasts gave −0.085%, with 0/7 improved groups. Different retention and a less recent reference speed change the estimand. Both designs can miss brief changes that end before the outcome minute.
- **The group average hides an individual.** In the main H+B comparison, 241b gains 0.007% in 580 minutes while 241a loses 0.216% in 586. With earlier movement only, both lose slightly. Selecting the best of 14 directions afterwards would exaggerate evidence. On the [one pair with stronger proximity evidence](https://github.com/DenisSergeevitch/whales2human/pull/401), training on 2005 and 2017 alone gives **+0.070%** on H+B and **+0.017%** with the earlier movement cutoff. These small counterexamples fall below 2% and come from the same encounter. One pair cannot establish a typical response.
- **A different forecast could still work.** This is a linear ridge comparison of annotation flags, not a bound for other acoustic features, other latencies or a nonlinear model. Seven groups give little precision. Their signs cannot be treated as independent trials because the training folds overlap.

## Does the duration of a completed buzz help?

The [initial design](PLAN.md) requires a recent A end and two prior positive ends in 30 minutes. On 1,360 opportunities, adding log duration to joint history, including end lag and prior duration, changes RMSE from 24.067 to 24.095 m/min. Gain **−0.231%**, with 4/7 positive groups. The B-only comparator was stronger at 23.400. An older duration gives −0.235%. All leave-one-group averages were negative. Pooling individual minutes changes the sign to +0.017%. Applying the alternative attachment corrections gives +0.010%. The point estimate on 241 is +0.108% and earlier-years transfer gives −0.193%. No sensitivity reaches the practical floor. Even forecasting A's own movement with its latest duration loses 1.023% over its joint comparator, so this signal feature has weak support as a general movement proxy.

With only the originally proposed S2648R pressure, six groups supply 767 forecasts and −0.261%. Filling just the missing 241b record gives 1,290 and −0.334%. The main analysis uses S160W pressure on both roles throughout 2019. Moving A by −20 or +20 s yields −0.635% or −0.217%. The 40 s buffer alone gives −0.217% and combining it with the two shifts gives −0.231% and −0.149%. Dropping 244 and 254 gives −0.370%. Only four groups remain before flagged disturbance.

## Why the social coda question remains open

[Exposure and reuse check](SUPPORT.md). In the seven paired time spans, the 64 CODA rows came from three deployment groups only. Six in 182 failed the nonnegative pressure-history gate. The remaining 58 mapped into just 12 eligible recipient minutes with the deep restriction lifted. Ten occurred in 241. Overlapping predictor and target intervals allow at most seven disjoint windows, five of them from that same pair. Greedy selection and exhaustive enumeration agree.

| Deployment group | CODA starts | Eligible starts | Distinct receiver minutes | Maximum disjoint windows |
| --- | ---: | ---: | ---: | ---: |
| 182 | 8 | 2 | 1 | 1 |
| 186 | 2 | 2 | 1 | 1 |
| 241 | 54 | 54 | 10 | 5 |

These are tag annotations. Both instruments could have caught the same emission. No identified independent recipient exposure is established. We did not fit a coda response. In Dominica the S19A positive-link inventory contains 461 row links on five dates in four nearby-date groups (2014 day 119, 2015 days 078 and 090/091, 2016 day 133). The five day counts are 94, 31, 256, 70 and 10. These are counts of table links, which can include partial links and repeated rows. Repeated views do not assign sound sources. We used no new Dominican pressure outcomes.

**Decision.** Retire the fixed next-minute feeding-mark forecast. For a coda test seek independent localization, bounded arrival and both pressure histories on several additional encounters. Prefer continuous, sub-minute movement and acoustic coverage with pre-arrival histories. Distinguish the effect of a signal's content from both animals responding to prey. Do not select controls by future dive phase. The [Gulf group echo finding](https://github.com/DenisSergeevitch/whales2human/blob/a3df39a55332502e570904e419397a761cec4baa/discoveries/down-after-a-call.md) remains a different question.

## Replay and provenance

Use Python 3.12.11 and NumPy 1.26.4. The replay is offline. Supply two files outside the checkout in a directory of your choice.

- Save Burslem, Miller and Isojunno's [experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1) as `input.RData`. [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), 8 October 2026, CC BY 4.0. Credit the 2005 and 3S field and acoustic audit teams. We use interval labels, timing, duration, pre-2019 depth, deployment clocks and disturbance fields.
- Save [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) from Wensveen et al. (2025) under its original name. [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) supplies 2019 depth and exposure fields. See [the data amendment](SCHEMA.md) for all authors and terms. The article is CC BY 4.0. No separate repository license was established. No raw tracks redistributed.

From the repository root, replace the path with the directory holding those two files. The output directory must be new. Omit the output option to discard derived files.

```sh
EXTERNAL=/path/to/local/archives
python3.12 -IB experiments/paired-signal/replay.py "$EXTERNAL" --output "$EXTERNAL/paired-results"
```

The other two inputs come from this checkout. We use the [Norwegian table reader](../tagged-course/norway/table.py) and the [merged link table](../../tools/coda-pairs.csv). For the latter, credit @lemonleks with Claude Code, [S3092L](../../SOURCES.md#s3092l-cross-tag-links), the Dominica Sperm Whale Project and the retagging by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [S19A](../../SOURCES.md#s19a-retagged-deployment). We count only the S19A links. No separate table license assumed. If the project files change, put the pinned versions next to the two archives in a fresh input directory before replaying.

```sh
PIN=a3df39a55332502e570904e419397a761cec4baa
git show "$PIN:experiments/tagged-course/norway/table.py" > "$EXTERNAL/table.py"
git show "$PIN:tools/coda-pairs.csv" > "$EXTERNAL/coda-pairs.csv"
```

[Input hashes](inputs.sha256) are checked on the actual copies before running any reader. No R objects are executed and no reserved outcomes are read. The preliminary inventory and clock check describe availability, including the missing 241b pressure in S2648R. The later fits use the amended source selection. The label “sending tag” in the event tally means the tag indexed as A. A mark could be heard on both tags. The first and last annotations delimit the retrospective span used for eligibility. They cannot establish continuous recording. At the movement cutoff the last A sample must be less than a minute old. This keeps the cutoff on its native grid. Both primary fits verify feature invariance to truncating available histories. Duration counts cover five minutes. Earlier activity in the event fit covers four minutes ending just before the recent flag.

[Independent reconstruction](verify.py) reads binary columns directly and solves the weighted ridge model by augmented least squares. The first verifier included an extra minute in the older count. Correcting only the verifier to the written four-minute rule reproduced the original fit. [Pointwise comparison](rows.py) matches the primary keys, predictors and targets within 1e−9. Group and directional MSE checks use relative tolerance 1e−10 and absolute tolerance 1e−8. The earlier cutoff has its own [second construction](before.py).

Expect 1,360 duration forecasts, 3,578 flag forecasts and 3,545 earlier-cutoff forecasts. The first gains printed for B are −0.2314%, −0.3226% and −0.0846%, respectively. The [12 output checks](expected.sha256) include the seven-group figure `comparison.svg`. The reference run ends with `All 4 inputs and 12 replay outputs match SHA-256.` A different numerical library can change last digits and fail this strict check. Inspect the exported files and numerical assertions before claiming agreement.
