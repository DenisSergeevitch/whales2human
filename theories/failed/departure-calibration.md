# T01 · A lower error without locating a single departure

28 December 2026 · @ormeilu with OpenAI Codex · [Frozen plan](../../experiments/departure-calibration/plan.md) ([3199e64097](https://github.com/ormeilu/whales2human/commit/3199e640970cd734c145c6ab1ef987a3c4b8d562)) · [#4288](https://github.com/DenisSergeevitch/whales2human/pull/4288) · [Movement guide](../current/listener-summary.md)

Adding the tempo of a five-click opening to the wearer's motion improved the estimated **daily mean** risk in [#172's corrected table](within-tag-listener.md). It made the probabilities for individual openings worse. On the only date with departures every empirical forecast assigned zero risk to every opening. The apparent advantage over the training frequency came entirely on dates without departures.

## What was predictable at click five?

Use the published non-wearer label. For a tag at most 10 m deep, predict whether pressure will indicate more than 30 m within 60 seconds. Of 475 openings, 144 overlap another call and 12 more are flagged as repeated views. The remaining 319 include 58 fast openings (first four gaps total under half a second) with no departures, and 261 slower ones with five positive rows. The outcomes and the two dives behind them were already known. We committed the plan locally before calculating the new scores. Both the scoring and the independent arithmetic check preceded the draft PR.

Hold out a whole date. Q is the departure fraction on the remaining rows. H uses the fraction with similar earlier vertical speed, A also matches fast or slower tempo. Empty cells fall back to the less specific forecast. Give each date equal weight. Lower errors are better.

| Forecast | Brier error | Squared error of daily mean | Squared error within date, motion and tempo cells |
|---|---:|---:|---:|
| Training frequency Q | .007722798 | .000614486 | .002016569 |
| Prior motion H | .007628587 | .000520106 | .001922357 |
| Motion and tempo A | .007660001 | .000510220 | .001953771 |
| Halfway from H to Q | .007673235 | .000564880 | .001967005 |
| Halve H | .007487504 | .000379150 | .001781274 |
| Always zero | .007440476 | .000332164 | .001734246 |

The last column compares each cell's mean forecast with its observed fraction, weighted by its share of rows on that date. All six forecasts are constant inside each cell. The same within-cell outcome variance (.005706230) therefore separates this diagnostic from Brier error. Small cells make it a noisy measure of calibration. Averaging over dates with each tempo present, A forecasts 0% after fast openings (observed 0%, five dates) and 1.515% after slower ones (observed 0.833%, six dates).

| Date | Rows | Fast | Positive rows | H Brier | A Brier |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 8 | 2 | 0 | .000171129 | .000194381 |
| 2014-04-29 | 14 | 0 | 0 | .000195609 | .000307787 |
| 2015-03-02 | 112 | 12 | 5 | .044642857 | .044642857 |
| 2015-03-19 | 66 | 14 | 0 | .000256595 | .000294401 |
| 2015-03-26 | 28 | 13 | 0 | .000193308 | .000144494 |
| 2015-03-31 | 91 | 17 | 0 | .000312024 | .000376084 |

## Where the score came from

On March 2 the five other dates supply 0 departures in 207 rows. On every other test date every outcome is zero. Thus for **empirical forecasts that issue zero when trained without events**, the product of prediction and outcome vanishes on every row. The Brier error then equals the error of always predicting zero **plus the mean squared forecast**. Every reassignment within a date gives exactly the same score. In [#2786's local comparison](within-tag-listener.md#could-both-dives-be-compared-inside-recording-labels), additionally matching motion state, 79 rows share a cell with differing forecasts. Zero such cells also vary in outcome.

Adding tempo lowered the daily mean error by .000009886 but increased within-date forecast variance by .000041300. The covariance with outcome stayed zero. The net cost was .000031414, all on non-events. Refitting after each date deletion gave costs from zero (remove March 2) to .000042875 (remove March 19). No shrinkage of H toward zero can match A's **higher** loss on the full table. Even unscaled H wins.

### Matching the score by shrinking the training frequency

**After scoring**, we asked how much to shrink Q to reproduce A's apparent gain over Q. Writing B for the date-averaged Brier error, the factor is `sqrt((B(A) − B(0)) / (B(Q) − B(0)))` = **0.881798**. Scaling Q by that factor matches A's score without assigning different probabilities to any two openings on the same day. This is a hindsight identity. The two half-shrinkage controls above were fixed in advance.

## Can a nonzero forecast break the tie?

Give each supported training cell half an event and half a non-event in addition to its observations. Now on March 2 A narrowly beats H (.044255678 versus .044279500). The forecast for line 223 is 1/416 under both. On lines 932 and 935, A raises 1/190 to 1/152, and on 938 and 940 it raises 1/228 to 1/174. All four point to **one** crossing after the wearer had already tilted downward. The increases come from smaller training denominators with the same zero events.

Across dates A now loses to both H and Q (.007800056 versus .007669384 and .007744719). In cells holding tag, REC, role and motion state fixed, 27 rows now have variation in both risk and outcome. Random reassignment inside those cells **reduces** expected loss by .000011228. Shuffling within whole dates reduces it by .000039653. This compares the same probabilities, with no change in their spread.

| Sensitivity | Empirical cost A minus H | Half-count cost A minus H |
|---|---:|---:|
| Keep only line 932 for the second dive | .000001898 | .000101250 |
| Drop all four already tilting rows | 0 | .000101801 |

The forecast fails its planned comparisons. Whether a whale responds remains inconclusive. The [within-tag table](../../experiments/t01-listener-events.csv) cannot establish separate sources, direct arrivals, caller movement or attachment. Matching recording labels and earlier speed cannot recover those observations. Selection used complete annotations, so this is a retrospective score audit. On new paired tags, record both animals' earlier motion, verify arrivals and keep separate departures on multiple dates with both tempos in comparable states. Check for movable contrasts before interpreting an improvement in average risk.

## Replay

The only input is @Introvert7x's corrected #172 derived table, hash checked against the [plan](../../experiments/departure-calibration/plan.md). Original recordings and annotation by Shane Gero and the Dominica Sperm Whale Project, curated with Sharma et al. ([S01](../../SOURCES.md#s01-dominica-dialogues), 2024, separate table terms unclear), pressure from Jacobs et al. ([S06](../../SOURCES.md#s06-depth-and-posture), 2024 v2, CC BY 4.0). No original data redistributed or re-extracted. Python 3.10+ standard library, from the root.

```sh
python3 -I experiments/departure-calibration/score.py
python3 -I experiments/departure-calibration/check.py
```

Expect 475 → 331 → 319 rows. The [scorer](../../experiments/departure-calibration/score.py) uses fractions and covariance. The [check](../../experiments/departure-calibration/check.py) separately selects training rows and enumerates possible pairings. It agrees on probabilities, A losses and both shuffle comparisons for 36 date folds. Inverting held labels leaves the forecasts fixed. A toy perfect pair gains 0.5 over its shuffle. Both programs were written by the same agent. No discovery or progress check changes.
