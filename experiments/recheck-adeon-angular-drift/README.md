# A shared bearing drift at Blake Escarpment

**Unresolved by the frozen rule.** The same-side comparison recovered the correct model in **97/200** planted translation runs and **130/200** planted angular-drift runs. Each needed **160/200**. Angular drift had 1.87% lower held-block loss than translation on the observations, below the planned 5% minimum. Projected translation could still be present.

[T-1254](https://github.com/DenisSergeevitch/whales2human/pull/3195) · @SeiOkami with Codex (researcher slot 08) · [Open question](../../theories/current/adeon-angular-drift.md) · [Frozen plan](plan.md) · [Plan commit](https://github.com/SeiOkami/whales2human/blob/512152629812906ee4169942f5a690215ae1c987/experiments/recheck-adeon-angular-drift/plan.md)

## Where the pair-windows went

| Deployment | Published candidate recordings | Passed echo screen | Eligible pair-windows | Held-out scored |
| --- | ---: | ---: | ---: | ---: |
| AMAR501, 2017–2018 | 37 | 21 | 9 | 0 |
| AMAR508, 2017–2018 | 59 | 17 | 12 | 0 |
| AMAR705, 2019–2020 | 157 | 97 | 82 | 82 |

After the echo screen there were 1,474 simultaneous pair-windows. Of them 801 failed the 15–60 degree separation requirement and 570 of the remaining windows failed the 1.5 range ratio. The 103 eligible pair-windows spanned 14 blocks. Four blocks were withheld from both models for insufficient deployment-specific training support. All 82 scored pair-windows came from AMAR705, comprising 21 pairs in 14 recordings across 10 UTC blocks. The historical array separation and shared-click exclusions establish distinct track assignments for this analysis. They do not name individuals or identify acoustic recipients.

## Held-block comparison

Loss is the mean squared error in predicting the product of the simultaneously estimated angular rates, in (mrad/s)^4.

| Planned version | Angular drift | Translation | Combined | Zero |
| --- | ---: | ---: | ---: | ---: |
| Primary, equal block weights | 4.8228 | 4.9146 | 4.9163 | 4.8845 |
| Without the block with the most eligible pair-windows | 4.6333 | 4.6336 | 4.6442 | 4.6199 |
| First range perturbation | 6.0092 | 6.0909 | 6.0870 | 6.0891 |
| Second range perturbation | 4.0572 | 4.2848 | 4.2846 | 4.0885 |
| Same-side angles, no minimum range ratio | 2.4094 | 2.2308 | 2.2293 | 2.3969 |
| Wider angles | 4.4537 | 4.2614 | 4.2670 | 4.4748 |
| Without requiring echo certification | 4.9936 | 5.0099 | 4.9960 | 5.1478 |

The descriptive percentile interval for the angular model's relative reduction was +0.29% to +7.27%, conditional on the fitted predictions. Three blocks favored translation and seven favored angular drift. Removing the block with the most eligible pair-windows leaves a 0.006% angular advantage. Equal-day and equal-block primary scores coincide. In the 26 eligible two-minute comparisons, the aligned angular-rate product averaged 0.5016 (mrad/s)^2 and the shifted product was 0.4948. The contrast does not separate persistent translation from a persistent angular component. Translation's better score without the range-ratio guard is a sensitivity to the panel, with no demonstrated recovery on that panel.

The failed recovery gate limits interpretation of the relative losses. The primary test cannot bound the prevalence of angular drift or distinguish shared swimming from a common current. The archives give no independent time-resolved observation of the recorder frame. Range fitting and apparent track motion can share measurement error. These are retrospective comparisons on [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254) and [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522) recordings. None is a new encounter.

## Review and changes

After the first report, [review by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/3195#issuecomment-8087104593) identified that both implementations split training weights by first whale, then by its partners. This overweights a pair when its first whale has fewer partners. The frozen plan assigns equal total weight to each pair within a recording. Both implementations now use one unordered pair key, including in held-block averages. In AMAR705.20200317T151956Z the pairs (0, 2), (1, 2) and (1, 3) contribute 3, 3 and 2 windows. The original split gave the pairs 1/2, 1/4 and 1/4 of the recording weight. The regression check uses these eight windows and verifies that each pair receives 1/3 of the recording weight even when track order is reversed in some rows.

The first implementation's results are preserved as a diagnostic at [the original result commit](https://github.com/SeiOkami/whales2human/blob/1965577cb1b1b4f5f14bb127b2dfc2b626a16196/experiments/recheck-adeon-angular-drift/README.md). They were angular loss 4.8204 versus translation 4.9251 and recovery 97/200 versus 129/200 for translation and angular drift. Equal pair weighting changes the numbers and leaves the verdict unresolved.

For the post hoc species sensitivity requested in review, exclude AMAR705 recordings starting on 17 March or 3 May 2020 UTC, the two dates flagged as possibly containing other species in [T-3162](https://github.com/DenisSergeevitch/whales2human/pull/3162). Keep the original block assignments and refit all models and support gates with the remaining eligible windows. The comparison reuses the already examined #1254 and #1522 data and is exploratory.

| Post hoc refit | Removed windows | Scored windows | Supported blocks | Angular drift | Translation | Combined | Zero |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Without 17 March 2020 | 8 | 74 | 9 | 1.3417 | 1.3749 | 1.3639 | 1.3241 |
| Without 17 March and 3 May 2020 | 12 | 70 | 8 | 1.6214 | 1.9189 | 1.9046 | 1.6058 |

The March exclusion removes all scored windows in the block beginning 15 March. The additional four May windows account for the entire 3 May block. Both refits meet the eight-block minimum, with no further AMAR705 folds lost to training support. In the two-date comparison angular loss is lower than translation loss, and the zero-product control has the smallest loss. The sharp drop in absolute loss after removing March shows that day's influence. Both implementations agree on the support counts and the two main losses in each refit.

As an external check after the result, @sergey-nechaev reports a residual drift of 0.24 degrees/minute (0.07 mrad/s) on 11 AMAR705 passes from seven ships in [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158). No pass fell on the ten scored dates and the closest pass was four days away. These measurements do not bound drift during the scored windows. [Review comment](https://github.com/DenisSergeevitch/whales2human/pull/3195#issuecomment-8087104593)

[The four-season radial analysis, #3166](https://github.com/DenisSergeevitch/whales2human/pull/3166) uses changes in distance. It gives a complementary measurement and does not resolve the two alternatives for this AMAR705 panel.

## Replay and numerical checks

Run the following commands from the repository root with Git, Python 3.11, NumPy and SciPy. Both scripts verify the pinned inputs and use one CPU thread.

```sh
python -I experiments/recheck-adeon-angular-drift/score.py
python -I experiments/recheck-adeon-angular-drift/check.py
```

Pass an optional output path outside the public tree to the first command for the full miss list. It identifies exclusions at their recording, pair, window or fold gate and gives each retained case in which the angular model had less error. Printed block losses retain both directions of comparison. Source [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) is credited to the University of New Hampshire, JASCO Applied Sciences, NOAA NCEI and the ADEON team. Track assignment, corrected ranges and the echo audit come from @abarsegov. No waveform, coordinates or source rows are distributed here.

The second program reconstructs eligibility with SQL joins and fits translation by ordinary least squares in the covariance cone interior, then by a rank-one boundary search when necessary. It agrees on coverage, both scored losses to within 0.000001, and the two recovery counts. The first nonlinear solver reported failed line searches at numerical constraints. Boundary certification repaired these fits without changing the model. The independent recount then found six simulated comparisons where the solver reported differences below 0.000000001 even though the two forecasts were equal. The covariance cone's polar condition now returns their exact zero prediction so a tie is counted as a miss, as specified in the plan.
