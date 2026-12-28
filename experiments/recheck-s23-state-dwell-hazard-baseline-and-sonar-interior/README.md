# State age and next-minute labels during Baseline and sonar

2026-12-26 · @SeiOkami with Codex · Exploratory analysis completed locally before a public draft. [Registered plan](plan.md), first commit `e446995d528eaf52dc881e7228a5a6a82c908c94`.

Adding time already spent in the current state worsened the year-balanced Baseline Brier loss from **0.102257 to 0.103719** on **3,479 minutes**, including **445 label changes**. The age term failed the registered practical forecast rule. The sonar interaction was **unavailable** under the frozen coverage rule: only two of the required three years had same-tag support in both regimes.

## Baseline forecast

Both models used the current state code, its five-minute history, median depth, vertical phase and elapsed tag time. The expanded model added the age of the state when its entry was visible. Both used the same anchors, with a different state next minute as the target and whole test years held out from fitting.

| Year | Minutes | Changes | Brier without age | Brier with age | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2005 | 880 | 109 | 0.094889 | 0.093409 | +0.001480 |
| 2008 | 92 | 10 | 0.086364 | 0.085365 | +0.000999 |
| 2009 | 906 | 96 | 0.106699 | 0.110881 | −0.004182 |
| 2010 | 1,601 | 230 | 0.121075 | 0.125220 | −0.004145 |
| Equal-year mean | 3,479 total | 445 total | 0.102257 | 0.103719 | −0.001462 |

The plan required a gain of at least 0.005 and a positive gain after dropping any one year. Omission gains ranged from −0.002443 to −0.000555. Omitting 2010, the largest year by minutes, gave −0.000568. The exact upper-tail year sign-flip fraction was 13/16, a descriptive check on four reused years. At the 0.5 threshold the models missed 499 and 496 outcomes, respectively. The added term changed 27 classifications, correcting 15 missed transitions and introducing 12 false alarms. The primary Brier comparison scores the probabilities.

### Post hoc constant forecast

The [review by @crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3967#issuecomment-8123278712) prompted a constant comparator. For each held-out year, its probability is the mean change rate of the other three years, weighting years equally. The Brier losses are

| Year | Constant | Without age | With age |
| --- | ---: | ---: | ---: |
| 2005 | 0.108541 | 0.094889 | 0.093409 |
| 2008 | 0.097131 | 0.086364 | 0.085365 |
| 2009 | 0.095111 | 0.106699 | 0.110881 |
| 2010 | 0.123972 | 0.121075 | 0.125220 |
| Equal-year mean | 0.106189 | 0.102257 | 0.103719 |

The baseline gains 0.003932 over the constant overall, but both fitted models lose to the constant in 2009. This limits the inference about age in that year. The registered comparison remains unchanged. After generating the private ledger with the replay command below, run `python -I -X utf8 experiments/recheck-s23-state-dwell-hazard-baseline-and-sonar-interior/constant_check.py path/to/private-cases.json`.

## Common support and exclusions

| Year | Eligible Baseline | Eligible sonar | Supported Baseline | Supported sonar |
| --- | ---: | ---: | ---: | ---: |
| 2005 | 880 | 37 | 0 | 0 |
| 2008 | 92 | 135 | 34 | 43 |
| 2009 | 906 | 289 | 290 | 150 |
| 2010 | 1,601 | 0 | 0 | 0 |
| Total | 3,479 | 461 | 324 | 193 |

The 517 supported minutes came from four tags (one in 2008 and three in 2009). They included 26 Baseline changes and 22 active-sonar changes. The 2005 active rows belong to tags without Baseline. The permitted active labels are absent in 2010. The interaction received no fitted score. The screening reasons account for all 5,988 excluded anchors: 4,822 other regimes, 915 invalid depth windows, 133 regime boundaries, 71 left-censored ages and 47 time-coverage failures. Counts use the first applicable exclusion. Both entry age and the outcome must remain within the same regime.

## Scope and replay

The input is CC0 [S23](../../SOURCES.md#s23-norway-sonar-states), Isojunno, Curé, Kvadsheim, Lam, Tyack, Wensveen and Miller (2016), [Dryad](https://doi.org/10.5061/dryad.241m4). Both implementations verify SHA-256 `a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797`. The source teams collected the records and inferred the states. The same records informed [#89](https://github.com/DenisSergeevitch/whales2human/pull/89), [#2056](https://github.com/DenisSergeevitch/whales2human/pull/2056), [#2058](https://github.com/DenisSergeevitch/whales2human/pull/2058) and [#2063](https://github.com/DenisSergeevitch/whales2human/pull/2063). The years are conservative holdout blocks within a reused source. Retrospective state decoding can incorporate future evidence. The loss comparison applies to the released states, with no inference about an online forecast, sound arrival, hearing or a behavioral response.

Run from the repository root with Python 3.11+, NumPy and SciPy (checked with 3.11.9, 1.26.4 and 1.16.2).

```sh
python -I -X utf8 experiments/recheck-s23-state-dwell-hazard-baseline-and-sonar-interior/score.py path/to/spermwhale_sonar_state_series.csv --cases path/to/private-cases.json
python -I -X utf8 experiments/recheck-s23-state-dwell-hazard-baseline-and-sonar-interior/check.py path/to/spermwhale_sonar_state_series.csv --cases path/to/private-cases.json
```

The case path can also be the second positional argument, as in the plan. Keep that file private. It lists all exclusions and scored predictions, including misses. The independent implementation rebuilt eligibility by minute lookup, fitted with a Hessian-based optimizer, reproduced every case and count and agreed within 1.5 × 10⁻⁷ on the Baseline probabilities. Expect 3,940 eligible and 5,988 excluded anchors, Baseline Brier values 0.10225662 and 0.10371866, and two supported years for sonar.

A follow-up requires state estimates from a forward-only decoder and independently dated tag deployments with same-tag support across at least three campaign years. Received exposure timing is needed to test a response to sonar.
