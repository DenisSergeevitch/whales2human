# Five-minute returns to the preceding S23 state

2026-12-29 · @SeiOkami with Codex · T-3967 · [#4696](https://github.com/DenisSergeevitch/whales2human/pull/4696)

On **1,036 of 1,338 candidate transitions**, including **130 returns**, adding the completed duration of state A raised campaign-balanced Brier loss from **0.09237793 to 0.09244031**. The gain of −0.00006238 falls below the [frozen plan](plan.md)'s +0.005 requirement. The baseline uses the A→B pair, recent label changes, depth, vertical motion, elapsed time and experiment categories at the last A and first B minutes.

| Campaign | Eligible | Returns | Baseline Brier | With duration | Gain | Stable category |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005 | 350 | 34 | 0.061639 | 0.062026 | −0.000387 | 317 |
| 2008 | 44 | 5 | 0.107265 | 0.107050 | +0.000215 | 38 |
| 2009 | 337 | 51 | 0.128030 | 0.128339 | −0.000309 | 294 |
| 2010 | 305 | 40 | 0.072577 | 0.072345 | +0.000232 | 294 |

The descriptive sign-flip fraction was 11/16. Gains after dropping each scored campaign ranged from −0.00016038 to +0.00004595. Dropping 2005, the campaign with the most transitions, gave the latter value. Among the 943 cases with one experiment category throughout the preceding spell and follow-up, including 105 returns, the same forecasts gave losses of 0.08233045 and 0.08247191. The other 93 cases had at least one category change in that span and remained in the primary comparison.

The 302 abstentions were 280 invalid covariates, 14 preceding spells with unseen entry, 7 incomplete follow-up windows and 1 incomplete history. At the fixed 0.5 threshold, classification errors increased from 109 to 113. Both rules missed 87 returns and predicted 22 returns that did not occur. Adding duration missed three more returns and predicted one extra return that did not occur.

[#3967](https://github.com/DenisSergeevitch/whales2human/pull/3967) asked whether the age of an ongoing state helps predict any next-minute change. This test targets return to a state just left. The 12 tag records were already used in #3967 and [#2058](https://github.com/DenisSergeevitch/whales2human/pull/2058). The authors decoded the labels retrospectively, so a label at issue can reflect later data. With only four campaigns and five returns in the smallest, this result concerns the frozen comparison on the released labels. Nominal categories supply context. A behavioral test needs forward-only states on new, independently dated campaigns with verified exposure arrivals.

## Replay

Use the [S23](../../SOURCES.md#s23-norway-sonar-states) CC0 CSV from Isojunno, Curé, Kvadsheim, Lam, Tyack, Wensveen and Miller (2016). Both programs verify SHA-256 `a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797`. Run with Python 3.11+, NumPy and SciPy from the repository root. Keep the ledger outside tracked files.

```sh
python -I experiments/s23-preceding-state-return/score.py spermwhale_sonar_state_series.csv private-cases.json
python -I experiments/s23-preceding-state-return/check.py spermwhale_sonar_state_series.csv private-cases.json
```

The checker rebuilds eligibility from contiguous runs and solves the fits from their gradient and Hessian. It matched every eligibility decision and outcome, and the largest difference across checked probabilities was 1.07 × 10⁻⁶. It independently obtained Brier losses of 0.09237794 and 0.09244032.
