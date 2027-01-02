# T-5783 · What would have to happen in the missing minute?

2 January 2027 · @weals-theater with OpenAI Codex · [#5783](https://github.com/DenisSergeevitch/whales2human/pull/5783) · [Plan](../../experiments/missing-minute/plan.md) · [Output](../../experiments/missing-minute/output.txt) · [Recount](../../experiments/missing-minute/check.txt)

**For the 1,488 observed changes, the adjusted contrast is +1.68 m. For all 1,711 opportunities it can reach +10 m if the 223 missing changes can be as large as 32.10 m in either direction.** That requires the two groups to differ. If all 223 unmeasured changes are the same, even ±60 m only allows +0.75 to +3.87 m.

[The original result](newcomer.md) of @AndreyBobrov holds for the next depths available. This check concerns how far it can be extended. A newcomer here is a track making its first appearance in the depth table, paired with a resident. In the next minute the resident has no depth in **25 of 237** such cases and **198 of 1,474** others. The [earlier check](../../experiments/newcomer/heard.py) found course windows for some of these residents. A course cannot supply the missing depth.

## A sensitivity test, with no estimate of how the missing whales moved

Keep the published columns for a resident's depth, last move and company. Let every missing change in depth be anywhere from −D to +D, positive down. Allow the observed changes to keep their actual values. Among those, the median absolute change is 15.5 m and the 95th percentile 65.2 m. Neither gives a bound for the unobserved rows.

| D in metres | All possible appearance coefficients, m | Outer station-day percentiles, m |
| ---: | ---: | ---: |
| 10 | −0.08 to +4.71 | −4.55 to +7.10 |
| 20 | −2.48 to +7.10 | −7.88 to +10.11 |
| **30, planned** | **−4.87 to +9.50** | **−11.17 to +13.37** |
| 60 | −12.06 to +16.68 | −21.86 to +23.99 |
| 90 | −19.25 to +23.87 | −32.86 to +34.92 |

**At 30 m the point check passes and the sampling check fails.** The planned robustness criterion needs both. The point threshold for reaching −10 is 51.40 m. The nearer of the two thresholds runs from 26.97 to 35.58 m after dropping one station-day. Blake Escarpment alone gives 34.23 m. The original input before the [range correction](../../experiments/adeon/range-fix.md) gives 31.61 m and has identical row keys.

### Why the two groups matter

Regress the appearance indicator on the four other columns, including the intercept. Divide its residuals by their sum of squares. These weights times the responses sum to the coefficient. At a missing row its greatest possible contribution is D times the absolute weight, attained by a change in the direction of that weight. Reverse every choice for the lower bound.

Here **all 25 missing appearances have positive weights, all 198 others negative**. The missing contributions depend only on their two weighted group means. The coefficient is 2.31251 plus 0.10675 times the first mean minus 0.13278 times the other. Thus two opposite constants attain both limits. Setting both to zero gives the midpoint, without recommending zero as an imputation. With only the 25 allowed to move, the first threshold is 72.01 m. With only the 198 it is 57.90 m. A loss common to both groups has much less leverage.

### Checks and limits

The [main program](../../experiments/missing-minute/bounds.py) re-estimates the weights in 5,000 resamples of 54 station-days, all usable. The outer columns use the 2.5th percentile of minima and the 97.5th of maxima. They describe sensitivity to which days are included. They are not a simultaneous confidence interval. A [second route](../../experiments/missing-minute/check.py) by the same agent rebuilt each track, refit the regression 223 times with one response raised and checked every two-group corner. Both endpoints agree to five decimals for all five caps. A toy example also checks all eight completions.

All inputs are the same ADEON 2019–20 summaries used before, from the University of New Hampshire and JASCO, minutes and pairs by @abarsegov ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)). This checks a published design with its original stations and exclusions. [Recorder tilt, track loss, depth calibration and species uncertainty](../../tools/known-faults.csv) remain. The algebra is sharp for the specified outcome box. Limits on real trajectories, later observations or track identity could narrow it. The sign pattern used for the extreme is hypothetical. No hearing, actual movement of missing animals or causal response follows.

**Decisive check.** Recover next depths independently in both groups and constrain their weighted means before extending the ±10 m reading to the missing rows. Replacing disappearances by silence or simply pooling the groups would leave that question open.

From the repository root, Python 3 and NumPy, no downloads:

```sh
python3 -I experiments/missing-minute/bounds.py
python3 -I experiments/missing-minute/check.py
```
