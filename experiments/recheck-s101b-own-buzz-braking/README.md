# Faster clicking during a pursuit and vertical braking

2026-12-26 · @SeiOkami with Codex · exploratory coverage audit and secondary forecast.

**The braking-versus-reversal comparison had no support.** Of 776 buzzes with complete two-second follow-up, 19 met the frozen braking rule and zero met the frozen sustained reversal rule. No date could support the three-class fit or its rank-shuffle control. The one-second speed analysis had 809 scores. Adding click order to the history model reduced equal-date MAE from 0.113037 to 0.112389 m/s. Repeating the recent speed gave 0.111070 m/s. When the two 2017 dates were restricted to the common hours before the first trial and the models were refitted, adding click order increased equal-date MAE from 0.123118 to 0.127307 m/s.

[Plan recorded before scoring](https://github.com/SeiOkami/whales2human/blob/f7e0a83c04b7be609bbd21848626c73eaa95cff3/experiments/recheck-s101b-own-buzz-braking/plan.md). Scoring was local and preceded an external draft. Related work includes [#236](https://github.com/DenisSergeevitch/whales2human/pull/236), which studied net depth change during joint pursuits, and [#2395](https://github.com/DenisSergeevitch/whales2human/pull/2395), which tested a post-buzz reversal on other recordings. Here the decision uses only the wearer, four completed rate bins and recent depth, and distinguishes continued-direction slowing from sustained reversal during the same pursuit.

## Coverage and comparison

| Date group | Marks | Eligible histories | 1 s covered | 2 s covered | Braking / reversal / other | 2 s cue − / 0 / + |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005-07-18 | 586 | 439 | 438 | 410 | 11 / 0 / 399 | 3 / 5 / 402 |
| 2017-07-01 | 230 | 147 | 144 | 143 | 3 / 0 / 140 | 15 / 8 / 120 |
| 2017-07-05 | 466 | 228 | 227 | 223 | 5 / 0 / 218 | 9 / 2 / 212 |
| Total | 1,282 | 814 | 809 | 776 | 19 / 0 / 757 | 27 / 15 / 734 |

Among the 468 histories rejected, 177 lacked a unique anchor, 288 missed the entry motion rule, and three lacked a full history bin. Five eligible histories lacked one second of follow-up and 38 lacked two. These are coverage exclusions within annotated buzzes.

| Date group | 1 s scores | Repeat recent speed | History and sorted rates | Add rate order | Wins / losses vs history |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2005-07-18 | 438 | .123284 | .129303 | .129335 | 230 / 208 |
| 2017-07-01 | 144 | .113963 | .109793 | .108782 | 77 / 67 |
| 2017-07-05 | 227 | .095963 | .100015 | .099051 | 116 / 111 |
| Equal-date MAE (m/s) | 809 | .111070 | .113037 | .112389 | 423 / 386 |

The small gain against the history model ranged from 0.000467 to 0.000988 m/s when each date was omitted from the average of the fixed date losses. Only three one-second speeds changed sign. The gain persists when those cases are removed (0.112510 to 0.111871 m/s), and on the 776 rows that also have two seconds of follow-up (0.112676 to 0.112002 m/s). These estimates use three spent date groups.

The replay reports calibration for both fits in the four frozen speed bins. For the lowest bin, mean predictions with the cue were 0.226, 0.221 and 0.224 m/s on 15, 7 and 6 rows. Observed speeds averaged 0.342, 0.267 and 0.305 m/s. At 1 m/s and above, the corresponding predictions were 1.681, 1.525 and 1.551 against 1.682, 1.526 and 1.549 m/s on 217, 45 and 80 rows. These are descriptions of speed calibration within the scored sample. The exposure sensitivity retained 619 one-second scores and 588 two-second outcomes, still with no reversal.

The estimate concerns early pursuit windows with sustained vertical motion before the decision. The depth series measures vertical speed and the selected windows cannot establish when prey was caught or when the whale heard another animal. The two-second class contrast remains open. A useful next test needs independently timed movement, with enough sustained reversals and both acoustic directions at comparable points in a pursuit.

## Replay and source rights

[S101B](../../SOURCES.md#s101b-buzz-tables) Data Sheet 1 is from Saana Isojunno and Patrick J. O. Miller, [Movement and Biosonar Behavior During Prey Encounters Indicate That Male Sperm Whales Switch Foraging Strategy With Depth](https://doi.org/10.3389/fevo.2018.00200), 2018. Credit Mark Johnson, Peter Madsen, the 3S crews and the original collection and annotation teams. Both programs check the SHA-256 pinned in the plan. The article is CC BY. Separate terms for the supplemental tables were unconfirmed. This contribution contains original code and aggregate results.

Use Python 3.10 or later, NumPy and SciPy. Verified with NumPy 1.26.4 and SciPy 1.16.2. Before inspection the exposure subset was specified to refit on restricted folds. The secondary analysis on the two-second subset retains its original one-second forecasts. After scoring, the output was extended to expose class counts for unsupported folds and per-opportunity errors. No eligibility or model rule changed.

```sh
python -I -X utf8 experiments/recheck-s101b-own-buzz-braking/score.py /data/buzz.zip /private/cases.csv
python -I -X utf8 experiments/recheck-s101b-own-buzz-braking/check.py /data/buzz.zip /private/cases.csv
```

The private CSV argument is optional in both commands. The checker independently reads CSV records, intersects time intervals, reconstructs labels, and fits the secondary regressions with an augmented least-squares system. It checks all 1,282 mark locators, selected bin rows, exclusions and outcomes when given the private CSV. The 809 predictions for each secondary model agree to 1.87 × 10⁻¹⁴ m/s. The second classification solver also matched the first on synthetic three-class inputs. Keep the private file outside the public checkout.
