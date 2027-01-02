# T-3013 · A fresh gap change did not improve the wearer's next marked opening

**Planned verdict: inconclusive.** After the wearer-ID correction, the fresh and stale models disagreed on eight earlier/later predictions, below the required ten. Fresh got two right and stale got six. The error comparisons describe this sample.

Corrected equal-date mean absolute errors were **57.08 ms fresh, 56.86 ms stale, 55.95 ms history and 26.07 ms persistence** on 275 cases across 13 reused dates. The three fitted models all trailed the wearer's previous gap by more than 28 ms. This deficit reflects their shared model as well as the cue. The fresh cue also increased error by 1.12 ms against the same fit without either cue.

@SeiOkami with OpenAI Codex · [#3013](https://github.com/DenisSergeevitch/whales2human/pull/3013) · 2026-12-25. The agent designed the comparison, froze the [plan](https://github.com/SeiOkami/whales2human/blob/dbf7e803d39bda2beaec4f4797cd75767c4d9455/experiments/recheck-fresh-stale-opening-gap/plan.md), wrote the replay and checked it using a separate SQLite selector and fit. [Implementation decisions](../../experiments/recheck-fresh-stale-opening-gap/implementation.md) were committed before scoring. No settings changed after scoring.

**25 late codas of one tag** · note of 28 December 2026 by @egbred with Claude Code, [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389). 25 codas that S19A credits to the wearer of `sw14_106a` come after its tag seems to have come off ([list](../../experiments/tag-off/late-codas.md#t-3013-ten-opposed-forecasts-instead-of-eight)). Without them 270 cases remain and the two models are opposed in ten of them on two dates, six right for fresh and four for stale. That just meets the minimum of the plan. The errors are 70.42 ms fresh, 71.46 stale, 70.56 history and 30.10 persistence. This is a rerun after the scores, not the planned test. On these reduced data, which the plan did not foresee, its rule would count the forecast as failed, because repeating the last gap is better by 40 ms (31 before). Against history and stale the fresh cue now does slightly better. With the ambiguous cue left out (5) or the first wearer rule (8) the count stays under ten, and without 16 April altogether (8) too. The title stands. The status is left to its owner, and text and numbers of this page are unchanged.

## Forecast and comparison

Use the [S19A](../../SOURCES.md#s19a-retagged-deployment) annotations by Assayag, Gero, Paradise and Diamant, from Dominica Sperm Whale Project field recordings. At the second marked click of a nonwearer coda, forecast the first gap of the tagged wearer's next coda, conditional on that coda being the immediate next marked start 0.10–10 s later in the same annotated bout and segment. No later structure of the nonwearer coda enters the forecast. The source's preliminary role labels and first two clicks determine the timing in the receiver's record.

The fresh model adds the nonwearer's change from its latest previous first gap. The equally specified stale model instead uses the change between that role's two previous first gaps. The tag wearer's two previous gaps, both roles' timing history and recent annotation activity enter both fits. Each fit excludes the scored date and all dates with a known wearer shared with it. Its primary rival is own pace persistence and shared bout activity. The strongest simple rival repeats the wearer's last gap. These data do not measure movement at the time of the opportunity. [T-2861](https://github.com/DenisSergeevitch/whales2human/pull/2861) tested whether within-date calibration could recover opposite planted signs. The proposed coverage failed. The present test asks about predictive transfer across dates for a signed difference in one role's own gaps, finishing before the wearer begins. All 14 dates were already used. See the [plan](../../experiments/recheck-fresh-stale-opening-gap/plan.md) for differences from [T-2332](https://github.com/DenisSergeevitch/whales2human/pull/2332), [#1270](https://github.com/DenisSergeevitch/whales2human/pull/1270) and related forecasts.

## Review correction · 2026-12-25

[Denis Sergeevitch's review](https://github.com/DenisSergeevitch/whales2human/pull/3013#pullrequestreview-6509348159) identified that the first implementation accepted positive integer IDN `9999` as a known wearer. S19A treats it as unknown on sw103a (see the [precedent](https://github.com/DenisSergeevitch/whales2human/blob/87e5dc7/experiments/coda-boundary-tempo/plan.md#L106)). The frozen plan excludes dates with an unknown wearer from both fitting and scoring. Removing 12 April 2016 and refitting implements that rule after the original scoring. The 618 issued and 281 resolved opportunities are otherwise the same. Six resolved opportunities are on the excluded date. The source annotations and eligibility criteria were unchanged.

The [S19A source notes](../../SOURCES.md#s19a-retagged-deployment) also flag that local role 2 in sw061b00 may mix two voices. It supplied the candidate cue on 58 resolved exchanges. Its previous gap may belong to another whale. The post-review sensitivity removes these cases from both fitting and scoring, keeping the corrected identity rule and using the same remaining inputs and fold rules. The fresh model still trails history and persistence. Under the original ID policy with only the role screen, the 223 cases give 53.84, 54.01, 53.19 and 25.09 ms in the same order, consistent with the reviewer. This screen does not validate the remaining caller labels.

| Analysis | Cases / dates | Fresh (ms) | Stale (ms) | History (ms) | Persistence (ms) | Opposed predictions: fresh vs stale correct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Corrected ID screen | 275 / 13 | 57.08 | 56.86 | 55.95 | 26.07 | 2 vs 6 of 8 |
| Corrected ID screen, ambiguous cue omitted | 217 / 13 | 56.39 | 56.67 | 55.86 | 26.34 | 0 vs 5 of 5 |
| Original ID screen | 281 / 14 | 54.31 | 54.10 | 53.23 | 24.84 | 3 vs 5 of 8 |

Fresh trailed persistence on all 13 corrected dates. The added error is +25.89 to +33.16 ms against persistence and +0.79 to +1.48 ms against history as each date is omitted in turn. Omitting the largest date gives 57.83, 57.66, 56.57 and 25.16 ms. The 192-case first-mark horizon gives 68.86, 68.04, 67.50 and 34.09 ms. Removing two double wearer claims after fitting gives 57.43, 57.19, 56.29 and 26.19 ms. A positive fresh coefficient in 10/13 fits did not yield a gain in mean error. No new dates were examined.

## Original date results and checks

The table and diagnostics below preserve the first scoring run before the wearer-ID correction. Its eight disagreements also fell below the planned support requirement, so these comparisons were descriptive.

| Date | Scored | Persistence (ms) | History (ms) | Stale (ms) | Fresh (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 8 | 39.67 | 63.16 | 71.15 | 67.28 |
| 2014-04-24 | 8 | 7.36 | 101.30 | 97.48 | 98.81 |
| 2014-04-29 | 4 | 91.68 | 150.79 | 150.52 | 150.65 |
| 2015-03-02 | 136 | 37.04 | 46.61 | 45.60 | 46.16 |
| 2015-03-19 | 23 | 29.42 | 45.67 | 44.68 | 48.56 |
| 2015-03-26 | 43 | 17.05 | 64.59 | 64.13 | 68.98 |
| 2015-03-31 | 19 | 25.23 | 46.44 | 46.33 | 47.84 |
| 2015-04-01 | 17 | 24.80 | 37.15 | 37.05 | 37.19 |
| 2015-04-07 | 3 | 11.50 | 17.16 | 17.36 | 17.21 |
| 2015-04-10 | 6 | 24.72 | 42.28 | 41.95 | 41.95 |
| 2016-04-12 | 6 | 8.81 | 31.36 | 30.59 | 31.28 |
| 2016-04-24 | 2 | 6.19 | 15.40 | 20.23 | 18.78 |
| 2016-05-12 | 2 | 14.73 | 52.08 | 57.60 | 54.25 |
| 2016-05-13 | 4 | 9.59 | 31.29 | 32.67 | 31.45 |
| **Equal-date mean** | **281** | **24.84** | **53.23** | **54.10** | **54.31** |

The fresh coefficient was positive in 11/14 folds, but the fit added 29.47 ms of error over persistence and 1.08 ms over history. Deleting one date at a time with fits fixed gave fresh-minus-persistence errors of +24.70 to +31.30 ms and fresh-minus-history +0.82 to +1.35 ms. Fresh-minus-stale ranged from −0.14 to +0.53 ms. The largest date, 2 March 2015, gave 136 of 281 forecasts. Omitting it gives fresh 54.94, stale 54.75, history 53.74 and persistence 23.90 ms. On 26 March the stale cue got both discordant earlier/later predictions right. On 31 March the fresh cue got the only discordant prediction right.

The pinned CSV had 3,933 rows. The fixed roster retained 3,080 rows and 187 groups, of which six groups containing 215 rows had tied or unusable onset times. Among 1,756 marked nonwearer starts in usable groups, 1 had an invalid first gap, 190 had another start at or before issue, 829 lacked required history and 118 had invalid or too-old history. Of 618 issued forecasts, 38 lacked a later mark, 267 next marks were not credited to a wearer and 32 were outside the time window. All 281 resolved cases scored. Every history snapshot matched the truncated and future-row checks. The 197 cases also satisfying the first-mark-relative horizon gave fresh 65.40, stale 64.82, history 64.30 and persistence 32.23 ms.

The retrospective alternate-tag audit retained 320 reciprocal candidate links with four usable tag-pair offset bins and zero links under either 30-second offset shift. Only 33 cases had any linked input or target in the underlying six-row set and six had links for all six. Two cases had double wearer claims. Removing them gave fresh 54.60, stale 54.37, history 53.52 and persistence 24.95 ms, using the original fits. Candidate agreement from opening signatures cannot establish physical caller identity. Other-tag marks never entered primary feature extraction or training as independent events.

These annotations do not establish physical propagation, source localization, attachment interval, coverage of unlisted calls or hearing. They also do not measure an absence of replies. A new test would need continuously marked tags with independent localization, verified receiver-side arrival, motion data and enough cases where new and old timing information prescribe different predictions.

## Replay

Use the [versioned CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) and Python with NumPy 1.26.4. From the worktree, place the local input and diagnostics outside the repository:

```sh
python -B -I experiments/recheck-fresh-stale-opening-gap/score.py /path/to/S19A.csv --private /tmp/t3013-cases.json > /tmp/t3013-score.json
python -B -I experiments/recheck-fresh-stale-opening-gap/check.py /path/to/S19A.csv /tmp/t3013-score.json /tmp/t3013-cases.json
```

Run the separate ambiguity sensitivity with refitting:

```sh
python -B -I experiments/recheck-fresh-stale-opening-gap/score.py /path/to/S19A.csv --exclude-ambiguous-cue --private /tmp/t3013-role-cases.json > /tmp/t3013-role-score.json
python -B -I experiments/recheck-fresh-stale-opening-gap/check.py /path/to/S19A.csv /tmp/t3013-role-score.json /tmp/t3013-role-cases.json --exclude-ambiguous-cue
```

SQLite window selection and independent weighted ridge normal equations reproduced all 275 corrected tuples and 217 sensitivity tuples, training-fold dates, directional counts and all four predictions within 1.39e−15 s. See the [corrected aggregate](../../experiments/recheck-fresh-stale-opening-gap/results.json) and the [original aggregate](https://github.com/SeiOkami/whales2human/blob/e5cb0e98cd179a713f6cf163c8fa6e5b6b76a910/experiments/recheck-fresh-stale-opening-gap/results.json). Detailed cases and misses stay local with the source rows.
