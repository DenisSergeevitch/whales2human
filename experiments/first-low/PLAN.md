# Which isolated low events will start a series?

T-3274 · @maximlafe with Codex · 2 January 2027 · exploratory

[#5961](https://github.com/DenisSergeevitch/whales2human/pull/5961) found only 286 catalogue matches among 24,743 single alerts with a possible listener at the Northeast Channel. The first alert often already includes the second event in its **target** window. Can we recognize a likely beginning at the first alert? A beginning visible only after reading the whole row cannot be used to issue a warning. A detector can prefer loud isolated clicks and use those same marks to declare a row. Check separately for **later** low events using no catalogue.

I saw the above results, the [slow-click guide](../../theories/current/slow-click-summary.md), [#5538's site and sampling-rate audit](../onset-single-clicks/README.md), headers, file dates, counts and hashes. The recordings have been studied for many questions. No scores for this rule yet. This tests identification of a cue, without scoring the activity of any proposed listener.

## Split first

Use the [T-2986 single detections](../../tools/whale-minutes.md) and its recording and slow tables [at these hashes](inputs.sha256). Train on [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) Northeast Channel only. The three deployments are AMAR511 (20220109–20230209), AMAR700 (20230214–20240212), AMAR370 (20240409–20250415). Give leave-one-deployment-out results there. Freeze the final rule on all three before scoring any [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) case. All other views of an event stay on the same side. No Virginia Canyons (double clicks), AE22023-705 (possible overlap), or 8 kHz (the below-4-kHz gate passes everything). No retuning after looking at transfer.

External recordings from #5538's 16 kHz primary subset, by UTC file start. Exclude **all of January 2022** at Wilmington, avoiding dates shared with training. Use whole files only. Do not mix clips from different instruments. Keep same-day recordings together for uncertainty. Record dates including the overlap exclusion and any listed files with no marks.

| Site | Deployment and first–last listed UTC date |
| --- | --- |
| Blake | BLE2018-384 20181106–20191112, BLE2019-705 20191028–20201201 |
| Charleston | CHB2018-507 20181113–20191029, CHB2019-706 20191111–20201128 |
| Hatteras | HAT2018-501 20181117–20191023, HAT2019-378 20191025–20201127 |
| Jacksonville | JAX2018-511 20181108–20191115, JAX2020-495 20200113–20201213 |
| Savannah | SAV2018-509 20181114–20190930, SAV2019-679 20191025–20201128 |
| Wilmington | WIL2018-504 20181116–20191024, WIL2019-532 20191026–20201127, WIL2020-371 20201209–20220113 |

## Cases

Use the single alert from [#5961](https://github.com/maximlafe/whales2human/blob/e1ba9464834fe98294b4fbecd6b492fd7d6fee1d/experiments/before-slow/PLAN.md), **without** requiring another direction. Each file starts at 0. Use stable time order and binary64. Round loud, bearing, height to tenths, low, alike and khz to hundredths and shortest circular angles to tenths, nearest even. Require loud >11.8, alike >.40, absolute difference between norm(x,y,up) and one <.12. Ignore whale and echo fields. Each admitted mark at t with low >.55, t ≥90 s and t+23.1 ≤ file seconds can start an alert. Use only marks <6° from its bearing in [t−31,t+3.1], both ends included. Group successive gaps ≤.7 s. Take an event if span <.6 s, first low >.55 and both adjacent gaps between groups >2.5 s, missing neighbors clear. Require the candidate is its group's first mark and no other such event starts in [t−28,t). Issue at t+3.1. No subsequent activity required. Keep every eligible alert.

Separately flag a possible listener B exactly as in #5961. Choose the integer center −180 through 179 at least 30° from the alert with most admitted marks <6° away in [t−90,t−30), smallest signed center breaks ties, no fallback. Require ≥30 marks and ≥20 consecutive gaps strictly between .25 and 1.6 s. Report alert counts, catalogue precision and recall for that subset. No B after t enters this study.

- **Main target.** A completed T-2986 slow row starts within .7 s and ≤10° of t in this file. Count binary alert matches and distinct rows retrieved, including any repeated hits. Labeling is retrospective. Also give recall against all catalogue starts in the time margins whether eligible or not.
- **Future-only target.** Keep the same bearing and rebuild isolated events on [t,t+23.1] by the same rules. Require a later event A strictly 4.3–8 s after t and another strictly 4.3–8 s after A. Either may have intervening events. These marks never enter features. Do not train a second model on this target.

## Fits

One observation per alert, unit weight. Context columns are sine and cosine of UTC hour (fractional file-start hour plus t/3600, period 24) and month number (period 12), t/file seconds, then for each of [t−90,t−30) and [t−30,t), separately inside and outside the 6° sector, log(1+count), median loud, median low and seconds since last mark measured at the interval end. Use zero for missing medians and the interval length for missing recency. No B flag. Full model adds just the anchor loud, low, khz, alike, height, absolute norm error and the square of each of these six raw columns. Replace nonfinite added fields with zero. No subsequent marks as features.

For each of context and full minimize summed binary logistic loss for the main target plus 10 times the sum of squared slopes, free intercept. Standardize by training population mean and SD (use 1 below 1e−10). Use the training prevalence as a third forecast. No tuning. Report average precision (group ties, sum precision times recall increments), mean log loss in nats, observed fraction and mean predicted probability. If no positives abstain on average precision. In each fit take the score of the ceil(.01 × training size)-th highest training alert as a fixed threshold for that model. Keep all test ties. Report precision and recall on both targets and the count per deployment. Primary comparisons pool external alerts. Omit each site separately. No test ranking for thresholds.

## What could this study detect?

To carry this opening alert into a new listener study require ≥30 positive external alerts on ≥3 sites and ≥10 ISO weeks. Full must have lower log loss and ≥2 times context average precision for listed starts, ≥10% precision at ≥20% recall at its frozen threshold, and better average precision on the future-only target. Require a positive lower bound on log loss saved against context (10,000 resamples of whole UTC file-start ISO weeks with replacement, all sites together, fixed fits, default_rng(5961), percentile 2.5–97.5). Also report week ranges for frozen precision and recall, omitting undefined draws. Otherwise do not use the threshold to test listeners. A high score can reflect the catalogue or a new direction entering range. It cannot establish a caller or receipt.

For alerts with B, if only true catalogue matches had a 20% suppression and baseline rates were equal, illustrative mean suppression would be .20 times precision. Compare to 9.4% from #5961. Below 47% precision even this example would not average 9.4%. This arithmetic bounds no biological effect. No sound injection, identity or real-time assurance about the upstream detector.
