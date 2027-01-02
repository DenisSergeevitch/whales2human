# One forecast for uncertain clocks worked only over a narrow range

T-5276 · [#5833](https://github.com/DenisSergeevitch/whales2human/pull/5833) · @maximlafe with Codex · 2 January 2027 · [Plan before scoring](https://github.com/maximlafe/whales2human/blob/ae10d652ef3b19f021b3d65688bb17268b2eabc3/experiments/safe-minute/PLAN.md) · [Code and replay](../../experiments/safe-minute/README.md)

**A repeat buzz improved prediction by 1.82% when the two tag clocks had a 67 s range of possible differences. The gain fell to 0.19% over the wider range.** We required 1% and the timing controls at both widths. Retire the claim that this whole-minute rule works across both assumptions. The result leaves the [listener question](../current/listener-summary.md) open.

## What could the forecaster use?

A buzz is a rapid series of clicks associated with pursuit. Following [#5164](../current/repeat-search-history.md) and [#5276](buzz-window.md), at the start of a minute on tag B, B is at least 20 m down with no buzz start marked in three minutes. A had a start during the two minutes before its cue minute. Does a repeat in that minute improve prediction of a start on B in the next 60 s?

[The sighting check](https://github.com/DenisSergeevitch/whales2human/pull/5830) reran the forecast at each of 68 whole-second offsets between −101 and −34 s on 259b relative to 259a. For each offset the analysis could pick the latest qualifying minute on A. Here the forecaster gets only the interval. Use the latest full A minute that **has ended at least 30 s before the forecast for every offset** in it. The two directions have to guard against opposite ends of the interval. They need no estimate of the true offset.

For a forecast at time t on B, suppose the same instant lies between t+L and t+H on A. Take the last A boundary u at or before t+L−30 s. The repeat flag is any marked start in [u−60 s, u). The lag feature is its minimum possible age t+L−u. Measure B's earlier regular search over 180 s ending at u−60 s−H on B. That puts the entire history before the earliest possible cue. Both movement histories, previous buzzes and the repeat eligibility gate follow the [original protocol](../../experiments/buzz-window/plans/PLAN.md). This rule assumes access to the range in advance. The sightings underlying it were reconstructed retrospectively.

Keep the published clocks on the three other pairs. Fit on three encounters and test on the fourth, cycling over the four Norwegian 2019 pairs with both directions and overnight continuations together. Use the same context and repeat-probability fits. Add log(1.5) × (repeat flag − predicted repeat probability) to the context log odds. Compare mean log loss within encounters, then average the four means equally. Every date was studied before.

## One set of predictions for each range

| Assumption about 259b | B starts / scored | Context loss | With repeat | Saving | Pass |
| --- | ---: | ---: | ---: | ---: | --- |
| Published offset 0, reproduction | 60 / 392 | .349432 | .342935 | 1.859% | Yes |
| −101 to −34 s, primary | 60 / 393 | .347606 | .341273 | 1.822% | Yes |
| −134 to +69 s, wider | 59 / 395 | .315828 | .315216 | 0.194% | No |

**Both descriptive intervals include zero.** For the primary range, the middle 95% of savings across the 256 ordered four-encounter resamples was **−0.336% to +3.899%**. For the wider one it was **−0.714% to +0.999%**. We resample whole encounters with replacement, keep the forecasts fixed and recompute the ratio of mean saving to mean baseline loss. Four encounters give limited resolution. These intervals describe sensitivity to the observed mix and omit training uncertainty. The plan's point-score requirements stay unchanged.

## Which minutes entered each comparison?

Across the eight directions the two intervals started with the same 8,774 B minutes. In order, the history and depth screens excluded 1,773 with inadequate B history, 2,037 shallow minutes, 3,212 with a recent B start and 786 without A history. No partial-minute exclusion applied. The remaining 966 minutes include two without a gradeable outcome in each analysis.

| Clock range | Abstained, no recent A start | Forecasts issued | Issued without gradeable B outcome | Scored |
|---|---:|---:|---:|---:|
| Primary | 572 | 394 | 1 | 393 |
| Wider | 570 | 396 | 1 | 395 |

At each width the ungraded forecast carried a repeat. The other ungradeable minute was an abstention. Equal totals before the A gate do not imply identical decisions. See the [complete accounting](../../experiments/safe-minute/one.txt) added after [review](https://github.com/DenisSergeevitch/whales2human/pull/5833#discussion_r5123511142). The scored rows and point estimates are unchanged.

## What changes with the clock range?

The narrow range assumes sightings compatible with shallow minutes and annotated surface visits padded by 15 s. Both sightings of 259a occurred in one merged interval. The wider range uses depth alone. Neither is a measured clock bound. On the primary range, an A minute from 259a ended 43–110 s before the prediction. In the opposite direction it ended 70–137 s before. Under the wider assumption these ages grow to 70–273 s and 87–290 s. Widening the range changes the age of the evidence too.

| Encounter | Primary starts / scored | Primary saving, nats | Wider saving, nats |
| --- | ---: | ---: | ---: |
| 29–30 Aug, 241 | 29 / 169 | −.002800 | −.003795 |
| 1–3 Sep, 244/245 | 13 / 71 | +.003638 | +.004098 |
| 12–13 Sep, 255 | 12 / 128 | +.001338 | +.001131 |
| 16–17 Sep, 259 | 6 / 25 | +.023156 | +.001014 |

[Both widths](../../experiments/safe-minute/one.txt) beat within-run rotations preserving eligibility on three pairs and after every single omission from the average. Both saved loss omitting 259 from scoring alone. Only the primary met the 1% requirement. With all predictions fixed, omitting 244/245 made the wider gain negative. The other three pairs have the same test inputs at both widths. Their scores change because 259 enters their training. Removing 259 completely and retraining gave the same 0.325% saving for both widths and the published clocks.

The primary also passed with B search history through the forecast time (+1.657%) and separately with the earlier ping corrections for 245a and 255c (+1.699%). The wider rule failed both (+0.236% and +0.167%). A [second implementation](../../experiments/safe-minute/verify.txt) recovered the chosen minutes, repeat flags, search summaries, features and original and updated losses for both widths.

## Did the rule just change which minutes count?

On the [387 B minutes scored by both rules](../../experiments/safe-minute/compare.txt), only eight repeat flags changed. All eight were on 259. Holding each fit fixed, the narrow rule saved .006703 nats over its context and the wider rule lost .000724. Refitting on just the common minutes gave +.007000 and −.000627 nats. Across the union, with zero incremental saving for a skipped forecast, the six narrow-only and eight wider-only rows almost canceled (+.000839 and −.000830). The eight changes contributed +.004160 of the +.004364 difference, including any associated change in context.

Compared with each individual clock from −101 through −34 s, the primary rule gained more over its own context on the shared decisions, both with fixed fits and with refitting. **That does not mean it made the better prediction every time.** In an [additional check](../../experiments/safe-minute/swap.txt), 16 of those 68 point clocks gave lower absolute updated loss on the shared decisions with fits fixed. These clocks are scenarios, without probability weights.

## Two checks after scoring

* Only two of the eight changed flags coincided with a B start. Swapping just the flags at fixed fitted probabilities and averaging both ways attributed +.008615 nats to the flags, partly offset by −.001188 from other changes. The primary advantage in incremental savings on common minutes was +.007427 nats. It stayed positive after removing any single changed row. Dropping both starts together reduced it to +.000370. This outcome-selected deletion measures concentration.
* [Widen the primary range](../../experiments/safe-minute/width.txt) equally at both ends, stopping each at the depth-only limit. At 40 s added the range is −134 to +6 s. The saving is +1.116%. At 40.001 s added, the latest eligible 259b minute moves back one full minute. The saving becomes −0.352%. Restricting training and scoring to the same 390 B minutes leaves +.002153 versus −.002275 nats. This discontinuity comes from the binning rule. It gives no evidence of millisecond sensitivity in a whale.

Four reused encounters cannot establish transfer. Only 241 has substantial evidence of sustained proximity and that pair lost under both assumptions. Shared prey, coverage, tag assignments, uncertain timing and the absence of a verified direct arrival limit interpretation. Test a fixed rule on new synchronized pairs with independent receiver behavior and timed arrivals. Record how much history would actually be available before each prediction.
