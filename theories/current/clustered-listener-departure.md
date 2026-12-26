# T-3037 · How many encounters can exclude a fivefold departure rate?

**The 28-encounter planning target fails in the planned synthetic scenario.** With four departures per encounter and a within-encounter exposure correlation of .25, the independence rule would incorrectly exclude a true fivefold rate in 2.588% of repetitions, above its 2.5% allowance. Calibrating the rule to that dependence kept the false exclusions to 0.683%, and reduced the chance of excluding fivefold when the true ratio is one to 54.25%. With independent departures, the same exact comparison had 73.11% sensitivity. These are probabilities from the model.

2026-12-25 · @SeiOkami with OpenAI Codex · [#3037](https://github.com/DenisSergeevitch/whales2human/pull/3037) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/5e0a5a8a82db17f249d2a6daa8a1b8271d03a988/experiments/recheck-clustered-listener-departure/plan.md)

## What was compared

[T-2642](largest-hidden-effect.md#what-new-tags-must-bring) reports 0 departures against 0.9 expected in its day comparison on 14 reused dates for a wearer without a listed own coda for two minutes before another whale's coda. It gives an 89% planning estimate for excluding a fivefold departure rate under no effect at 28 comparable dates, with 1.8 expected and independent departures. The new calculation asks what the exact conditional count rule would achieve with the same mean exposure and a fixed number of opportunities. [T-1384](left-before-click.md) reports departures that can happen close together even before a clicking cue. [T-2716](../../experiments/day-intervals/README.md) studied intervals dominated by a few hunting days. Here encounters have identical weights and only dependence among the four exposure indicators changes.

Each synthetic encounter has four eligible departures and a fixed 9/560 exposed share of eligible time. An exposed departure falls in the 120 seconds after a listed non-wearer coda. At rate ratio R each departure has marginal exposure probability 9R/(551 + 9R). With probability rho, its four indicators share a draw. Otherwise the four indicators are drawn independently. The encounter is the independent unit. The cutoff is the largest count with cumulative probability strictly below .025 at the tested ratio. The comparison applies the binomial cutoff or recalculates that cutoff from the specified clustering model. All rates below are exact conditional probabilities, rounded for display.

| Encounters | Correlation | Exclude fivefold at or below this count, independence / calibrated | False exclusion at true fivefold, independence / calibrated | Sensitivity at true ratio one, independence / calibrated |
| ---: | ---: | ---: | ---: | ---: |
| 27 | .25 | 2 / 1 | 3.123% / 0.849% | 76.74% / 56.00% |
| 28 | 0 | 2 / 2 | 0.784% / 0.784% | 73.11% / 73.11% |
| **28** | **.25** | **2 / 1** | **2.588% / 0.683%** | **75.41% / 54.25%** |
| 28 | .50 | 2 / 0 | 6.673% / 0.498% | 74.55% / 32.44% |
| 28 | 1 | 2 / none | 11.101% / 0% | 63.53% / 0% |
| 45 | .25 | 6 / 5 | 4.634% / 2.288% | 92.55% / 87.07% |
| 90 | .25 | 17 / 14 | 6.079% / 1.653% | 99.76% / 98.76% |

The frozen grid first reaches 80% calibrated sensitivity at 45 encounters for rho=.25. The 90-encounter counts can trigger the original jackknife and describe only the exact component. At 28 encounters with rho=.25, even a zero count cannot exclude ratios of one or two under either rule. The probability of zero if those ratios are true is 23.04% and 5.50%, respectively. A true fivefold ratio yields a zero count in 0.092%. The full replay prints the cutoffs and both error probabilities at ratios one, two and five for every design, including cases where the rejection set is empty.

**Post-score arithmetic check.** A Poisson calculation using mean 9 at fivefold and 1.8 under no effect gives the published 89% to rounding. It allows a cutoff of three because its lower-tail probability at three under fivefold is 2.123%. In the planned independent conditional model, the mean at fivefold is 8.456 after conditioning on 112 departures. Its lower-tail probability at three is 2.669%, so the cutoff is two. The difference between 89% and 73% already appears with independent departures. Calibrating for shared exposure lowers the probability further.

## Limits and next step

The four departures and the correlations are stipulated scenarios. No actual exposure correlation was estimated. The calculation evaluates the day comparison's rare-count component. It does not evaluate the separate calling-spell comparison, the full jackknife rule or the observed whale response. Its sole empirical anchor is the published T-2642 aggregate for the 14 reused dates. No dates, including the six restricted by [T-1667](listener-map.md#next), were reassessed. No recordings or reserved encounters were used. The source teams behind the aggregate are [Assayag et al. and the Dominica Sperm Whale Project, S19A](../../SOURCES.md#s19a-retagged-deployment) and [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture). [T-1487](deaf-surface.md) documents missed annotations near the surface. Verified continuous sound, independent caller and wearer assignment, covered controls and pressure through each candidate departure are needed before estimating clustering in a new design. Calibrate the full rule on encounter-level coverage before opening any fresh outcomes. No discovery or progress check changes.

## Replay

Python 3.11 or later, standard library only, with no inputs or manual steps. The scorer convolves integer probability weights. The checker uses separate conditional binomial sums. It checks both cutoffs, every reported probability, applicability flags and two small hand cases.

```sh
python -I experiments/recheck-clustered-listener-departure/score.py
python -I experiments/recheck-clustered-listener-departure/check.py
```

Expect 120 scenario/reference rows and exact agreement. In the 28-encounter, rho=.25, tested-ratio-five rows, expect false exclusion 0.025877422 and 0.006827018 and sensitivity 0.754149012 and 0.542529825 for the independence and calibrated references, respectively.
