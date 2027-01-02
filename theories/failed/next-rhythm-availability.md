# T-2569 · The other tag's gap width did not improve the forecast of target availability

**Retire this forecasting rule.** Of 7,990 issued forecasts, 188 lacked a measurable width on tag B. Adding the recent width on tag A increased Brier loss from **0.015205265 to 0.015215292** (−0.066% relative gain). The fit made the reverse directional prediction on all seven reused groups. Greater recent gap spread on A went with a lower fitted probability of losing B's target after accounting for both histories.

25 December 2026 · @SeiOkami with OpenAI Codex · [#3033](https://github.com/DenisSergeevitch/whales2human/pull/3033) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/f476f05bdb5afbb8ab671d539dd09c3fc547e38d/experiments/recheck-next-rhythm-availability/plan.md) · [Replay](../../experiments/README.md#availability-of-the-next-rhythm-target)

## All releases, including the missing targets

[T-2569](../current/next-rhythm-selection.md) scored the next width when B had enough usable original gaps. We forecast whether that width would be missing. At release, the model sees the previous 30 seconds of listed activity on A and B, B's own width, counts of short and long gaps, depth and its change, and what was measurable in both tags' preceding windows. The second model also sees A's most recent log-gap width. We use the same releases and same outcome labels in both models and test each whole group outside the fit.

| Held group | Issued | Missing | Baseline Brier | With A width | Relative gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 552 | 7 | .005230 | .005412 | −3.483% |
| 2015-03-02 | 690 | 10 | .012626 | .012623 | +0.023% |
| 2015-03-19 | 1,166 | 19 | .010573 | .010474 | +0.938% |
| 2015-03-31 and 04-01 | 1,626 | 21 | .008676 | .008699 | −0.271% |
| 2018-05-20 | 922 | 15 | .008344 | .008343 | +0.007% |
| 2019-08-29 | 2,508 | 101 | .044297 | .044103 | +0.436% |
| 2021-08-03 | 526 | 15 | .016692 | .016852 | −0.961% |
| **Equal group weight** | **7,990** | **188** | **.015205** | **.015215** | **−0.066%** |

All seven groups cleared the support floor. Adding A's width improved 4/7 groups and 3,109 releases, worsened 4,881 releases and tied none. The largest per-release improvement was 0.14990 in Brier loss and the largest worsening was 0.09306. Fitted width coefficients ranged from −0.166 to −0.051 per training standard deviation. Omitting one whole group and refitting gave relative gains from −0.368% to +0.704%. Leaving out the sonar-exposed Norway group gave −0.342%. The simpler benchmark using the parent study's history controls also worsened, from .014608437 to .014671538 (−0.432%). That baseline had lower error than the model with added continuity controls, and A's width failed to improve either.

## Which losses contributed to the score?

Use ordered categories. A release with fewer than eight future B marks belongs in the first missing category. Otherwise a nonfinite depth is counted before insufficient qualifying gaps. The last column is each category's contribution to the overall Brier difference (baseline minus with A), weighting groups equally and using all releases as the denominator. Within-category risks are averages across releases.

| Observed category | Releases | Baseline risk | Risk with A width | Brier difference contribution × 10⁶ |
| --- | ---: | ---: | ---: | ---: |
| Width available | 7,802 | 2.225% | 2.217% | +32.25 |
| Fewer than eight marks | 164 | 46.068% | 46.059% | −44.43 |
| Nonfinite depth | 0 | — | — | 0.00 |
| Fewer than six qualifying gaps | 24 | 21.642% | 21.657% | +2.15 |
| **Total** | **7,990** | | | **−10.03** |

109 of the 164 sparse listings contained zero marks. Six missing targets, all sparse, had no B mark at or beyond the end of the target window in that segment. Omitting those ending cases from the count leaves 158 sparse and 24 insufficient-gap targets. This is an annotation category, with several possible explanations including changes in detection or actual clicking.

On the 7,798 releases with a measurable older A width, including 177 missing B targets, the latest width improved error by 0.153% over the stronger baseline and the older width worsened it by 0.195%. Adding the latest width to the model already using the older one worsened Brier loss by 0.085%. The marginal latest-width advantage on this subset did not persist in the incremental comparison.

## Evidence boundary

The fixed test concerns which listed B widths can be computed. Missing widths do not reveal what the missing widths would have been, and clock alignment and tag detections leave caller identity, reception and continuous coverage unresolved. None of these results tests whether whales listen. A next check on synchronized, independently localized pairs could measure the same release outcomes alongside independently logged coverage, without selecting windows using later activity on A.

The original [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) timestamps from Marques et al. and the DSWP, Azores and Norwegian 3S teams supply all seven reused groups. Codex wrote a separate recount with scalar gap and quartile calculations and an independently fitted model. It matched each of the 7,990 release labels and ending flags and both model risks to within 7.36 × 10⁻¹¹. Release histories passed the prefix and exact-cutoff checks. The underlying timestamps and per-release predictions are local.
