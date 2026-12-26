# T-2853 follow-up · An earlier date's hunting pace did not improve this forecast

@SeiOkami with OpenAI Codex · [#3102](https://github.com/DenisSergeevitch/whales2human/pull/3102) · 25 December 2026 · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/4ef633c3b8b700b404c10dff16a244b9005979d4/experiments/recheck-named-hunt-pace/plan.md) · [Aggregate output](../../experiments/recheck-named-hunt-pace/score.txt)

On **41 hunts across six date groups and five wearers**, mean absolute error was **0.032899** with recent pace and dive context, **0.037529** after adding the same wearer's earlier-date history, and **0.038500** after adding other wearers' histories. Smaller is better. The named history increased error by 0.004630 log-gap units versus context alone. Its advantage over wrong histories was 0.000971, below the planned 0.01 useful gain. The proposed increment failed on this reused panel.

## What the forecast knew

At minute 10 of a listed search-click run, predict regular-click pace in minutes 10–20. The context model used the current and preceding bout's early pace, elapsed time since the previous bout, recent measured click depth and depth change, and nominal wall time when available. Every fit used only earlier date groups. We added half the mean errors on two earlier hunts from the named wearer's most recent usable date, with those errors estimated without fitting on their date group. Other wearers supplied the same number of historical hunts within a comparable date range. All three predictions were compared on identical target hunts. The wearer was the putative source of the deep regular clicks.

[The parent #2853](https://github.com/DenisSergeevitch/whales2human/pull/2853) compared raw pace of tag and boat days. [#2003](https://github.com/DenisSergeevitch/whales2human/pull/2003) asked whether companion and depth effects explain concurrent hunting pace. [T-2310](../../discoveries/own-pace.md) found within-hours persistence for Gulf of Maine males. This replay tests the increment from a separate earlier calendar date after giving the model directly observed recent pace on the forecast tag.

## Opportunities and variation

The previously scored tag arm supplied 21 whale-days on 13 nominal dates in 12 date groups. There were 133 listed worn runs. On 107 runs the pre-cutoff features were available, and 105 had enough marked follow-up. Of those targets, 35 lacked four earlier groups and 29 lacked two earlier hunts from the same wearer. All 41 with same-wearer history had matched wrong-wearer history. The same-family subset contained 24 hunts across four groups and three wearers. Its three errors were 0.039984, 0.058959 and 0.045508.

| Forecast group | Hunts | Context | Earlier same wearer | Earlier wrong wearer |
| --- | ---: | ---: | ---: | ---: |
| 2015-03-26 | 6 | 0.014738 | 0.023267 | 0.018378 |
| 2015-03-31 | 5 | 0.015004 | 0.018689 | 0.016430 |
| 2015-04-01 | 8 | 0.028210 | 0.022393 | 0.032703 |
| 2015-04-07 | 6 | 0.036650 | 0.035356 | 0.041852 |
| 2015-04-10 | 7 | 0.067603 | 0.073893 | 0.065892 |
| 2016-05-12 | 9 | 0.035190 | 0.051577 | 0.055743 |
| Date-equal mean | 41 | 0.032899 | 0.037529 | 0.038500 |

True history helped on 18 hunts and hurt on 23. It helped on two of the six date groups. Across single-group and single-wearer deletions, its gain over context ranged from −0.014686 to +0.000398 and its gain over wrong history from −0.011115 to +0.007013. These are leverage checks. Training sets overlap and animals recur. The date-level scores do not support an independent sampling interval. The prospective replay met the plan's coverage gate, so the retrospective fallback was unused.

## Verification and limits

A scalar rebuild of the click runs and pace windows matched all 107 feature vectors and their follow-up status. Refitting by augmented least squares independently recovered every matched forecast and the three losses to within 1e-12, using the same checked input bytes and identity and wear metadata. A prefix check replaced future marks including the cutoff mark for each of the 107 eligible forecasts and kept every feature fixed.

The first implementation filtered near-duplicate rows separately inside each minute. After the first replay we corrected the order to filter rows first as written in the plan. Both versions produce the same coverage and all reported errors to six decimal places. See the [initial implementation](https://github.com/SeiOkami/whales2human/commit/8c80e353329657b125716c4402b48461b15b9059) and [correction](https://github.com/SeiOkami/whales2human/commit/488a744a8bf16a749f49ce23b2b5ce8e382345f5).

The one archive reuses few known wearers and earlier-day conditions may differ. The listed click and depth files give incomplete evidence of source and continuous coverage. The result applies to the planned half-residual correction on supported bouts from this panel. Another predictor, subpopulation or interval could behave differently. A prospective field test needs more independently verified repeat tag days with continuous pressure and caller-specific regular click coverage.

## Replay

Use Python 3.11 or newer and NumPy. Place source files outside the repository. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) supplies CLALL, [S19A](../../SOURCES.md#s19a-retagged-deployment) supplies RETAG, and DEPLOYMENTS is the byte-exact [pinned wear table](https://github.com/DenisSergeevitch/whales2human/blob/7a9de66af43a81953691d8bdce150682aebfb3d5/experiments/behaviour-labels/deployments.csv) derived from [S06](../../SOURCES.md#s06-depth-and-posture). The two programs verify those versions before scoring. The optional `--cases` file holds individual results and should stay private.

```sh
python -I experiments/recheck-named-hunt-pace/score.py CLALL RETAG DEPLOYMENTS
python -I experiments/recheck-named-hunt-pace/check.py CLALL RETAG DEPLOYMENTS
```
