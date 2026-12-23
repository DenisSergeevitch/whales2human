# T02 — Event selection can reverse tempo slopes, but neither slope beats persistence

**@hey-dmitri · [#1181](https://github.com/DenisSergeevitch/whales2human/pull/1181) · 2026-12-22.** ChatGPT chose the diagnostic, froze the [plan](https://github.com/hey-dmitri/whales2human/blob/4a1ef4a3c1f62584060b9c8cb6dcebf650fabb0e/experiments/tempo-sign-bridge-plan.md), implemented the bridge and checked it separately. **Exploratory; no new biological finding.**

[#6](https://github.com/DenisSergeevitch/whales2human/pull/6) found positive cue coefficients on its 114 returns, while our corrected [#9](https://github.com/DenisSergeevitch/whales2human/pull/9) found negative coefficients on 54 returns. Both lost to repeating the wearer's pace. [#1175](https://github.com/DenisSergeevitch/whales2human/pull/1175) found only four complete alternate-tag cases on one date. Does changing scale explain the sign discrepancy? Can different event selection reproduce it under a common model?

## Frozen comparisons and verdict

At the fifth recorded click of an incoming nonwearer-role coda, predict the first-to-fifth duration of the next eligible wearer-role coda, conditional on a measurable annotated return. The units are seconds internally and milliseconds for errors. Role labels are **not independently verified animals**. S01 is the same seven development dates already used by both parent studies; all views of a day remain together. Missing mark coverage cannot establish silence. The forecast neither verifies direct sound paths nor observes movement or sound arrival at the recipient.

The #9 parent is replayed exactly (54 cases, 22 REC, five dates). The #6 cohort is an explicitly acoustic-only projection: it retains that study's primary tags, prefix-based focal-dispute and competing-mark checks, earliest-return rule and 16 s limit, but omits only the motion availability gate and **all** motion values. Its 118 cases are not the published 114. Input inventory: 1,525 incoming starts; 118 scored, 268 short cue, 123 competing cue, 310 wearer active, 545 no history, 29 ambiguous history, 89 repeated history, 21 missing return, 3 short target, 19 ambiguous target. Across all candidate tags 92 wearer marks have competing focal-prefix claims. #9 separately screens equal-length all-ICI competing focal claims and uses 0.25–10 s return latency, immediate preceding role 2 and longer history. The 54 vs 118 exact (date, prior, cue, target) triples overlap in only 34 cases, not independent samples.

| Recording date | #9 | #6 acoustic-only | Exact triples in both |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 5 | 7 | 4 |
| 2014-04-24 | 0 | 4 | 0 |
| 2014-04-29 | 0 | 3 | 0 |
| 2015-03-02 | 23 | 57 | 16 |
| 2015-03-19 | 9 | 11 | 6 |
| 2015-03-26 | 9 | 23 | 5 |
| 2015-03-31 | 8 | 13 | 3 |
| Total | 54 | 118 | 34 |

All #9 cues are local role 2. #6 projection has 93 role-2, 18 role-3, 6 role-4 and 1 role-5 cues. The two selectors also differ in return window, credit screen, competing marks, activity gates, one forecast per previous wearer call, history and dates represented. The selected cohort is a composite intervention, not an isolated single gate.

**H1 (scale alone) failed.** With the original #9 eight features, absolute log-duration fits gave 0/5 and 2/5 positive added coefficients at ridge penalties 1 and 10; raw duration gave 0/5 and 3/5. The predeclared requirement was majority positive on raw at both penalties and majority negative on log at both. Changing scale alone does not meet it. Exact parent log RMSE recovered: history 0.2289775371, history + cue 0.2254400938, repetition 0.1913711870.

**H2 (event selection suffices in the acoustic-only bridge) met its limited diagnostic criterion.** With the same four history features (previous span, time since prior start, count of wearer and other starts in the previous 16 s) and predicting change in raw duration, #9 has 1/5 then 0/5 positive slopes; #6-projection has 7/7 then 7/7 at respective penalties 1 and 10. Thus event selection can reproduce the sign reversal even with identical features, scale, response coding and penalty. This **does not establish why the actual movement-conditioned #6 model differs**; it demonstrates sufficiency of this particular composite cohort switch under a restricted model.

## Forecast errors

Equal-date mean absolute error in milliseconds (lower is better). Each fold trains only on other dates. For the primary H2 raw/change comparison:

| Cohort / ridge penalty | History | + incoming span | Repeat previous | Added-cue positive folds |
| --- | ---: | ---: | ---: | ---: |
| #9 / 1 | 108.98 | 115.08 | **64.50** | 1/5 |
| #9 / 10 | 99.50 | 102.58 | **64.50** | 0/5 |
| #6 projection / 1 | 83.16 | 78.12 | **51.82** | 7/7 |
| #6 projection / 10 | 79.74 | 75.43 | **51.82** | 7/7 |

At penalty 10, omit dominant 2015-03-02 from held-date predictions: 74.47 → 78.07 ms for #9 (repeat 45.92); 71.87 → 66.96 ms for #6 projection (repeat 40.00). Keep the same trained predictions — not a refit excluding the large date from training. On 45 comparable #9 cases, actual vs one-step within-REC/role shifted cues yield 93.66 vs 93.84 ms; on 98 #6-projection cases 71.40 vs 69.72 ms, i.e. broken links do better. A positive coefficient alone is not evidence that the earlier cue supplies useful information about the next opening. No raw baseline/enhanced forecast is nonpositive.

All 24 frozen fits follow. `+folds` is the number of positive training-fold cue coefficients; these overlapping folds are not independent statistical trials. Date-level scores and signed standardized coefficients are printed in full by the replay, as well as fold signs, dominant-date omission, rotation and nonpositive counts. No model was selected after scoring. All 24 added-cue forecasts lose to repetition.

| Cohort / features | Span scale | Response | Ridge | +folds | History MAE | Cue MAE | Repeat MAE |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 9 | log | absolute | 1 | 1/5 | 113.19 | 113.00 | 64.50 |
| 9 | log | absolute | 10 | 4/5 | 134.03 | 137.75 | 64.50 |
| 9 | log | change | 1 | 0/5 | 115.48 | 120.05 | 64.50 |
| 9 | log | change | 10 | 0/5 | 104.51 | 105.23 | 64.50 |
| 9 | raw | absolute | 1 | 3/5 | 113.03 | 118.17 | 64.50 |
| 9 | raw | absolute | 10 | 5/5 | 141.88 | 143.07 | 64.50 |
| 9 | raw | change | 1 | 1/5 | 108.98 | 115.08 | 64.50 |
| 9 | raw | change | 10 | 0/5 | 99.50 | 102.58 | 64.50 |
| 6-proxy | log | absolute | 1 | 7/7 | 102.23 | 93.06 | 51.82 |
| 6-proxy | log | absolute | 10 | 7/7 | 120.60 | 109.30 | 51.82 |
| 6-proxy | log | change | 1 | 7/7 | 99.69 | 90.52 | 51.82 |
| 6-proxy | log | change | 10 | 7/7 | 94.15 | 86.67 | 51.82 |
| 6-proxy | raw | absolute | 1 | 7/7 | 85.44 | 80.11 | 51.82 |
| 6-proxy | raw | absolute | 10 | 7/7 | 103.61 | 94.96 | 51.82 |
| 6-proxy | raw | change | 1 | 7/7 | 83.16 | 78.12 | 51.82 |
| 6-proxy | raw | change | 10 | 7/7 | 79.74 | 75.43 | 51.82 |
| 9-parent | log | absolute | 1 | 0/5 | 133.11 | 126.14 | 64.50 |
| 9-parent | log | absolute | 10 | 2/5 | 133.17 | 134.15 | 64.50 |
| 9-parent | log | change | 1 | 0/5 | 129.42 | 123.66 | 64.50 |
| 9-parent | log | change | 10 | 0/5 | 115.83 | 115.20 | 64.50 |
| 9-parent | raw | absolute | 1 | 0/5 | 117.36 | 115.98 | 64.50 |
| 9-parent | raw | absolute | 10 | 3/5 | 127.94 | 131.80 | 64.50 |
| 9-parent | raw | change | 1 | 0/5 | 112.82 | 110.73 | 64.50 |
| 9-parent | raw | change | 10 | 0/5 | 101.39 | 102.72 | 64.50 |

### Date breakdown: raw/change, ridge 10

| Cohort | Date | n | History MAE | Cue MAE | Repeat | Added coefficient |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 9 | 2014-04-16 | 5 | 51.85 | 59.87 | 13.57 | -0.009916 |
| 9 | 2015-03-02 | 23 | 199.59 | 200.62 | 138.81 | -0.006543 |
| 9 | 2015-03-19 | 9 | 82.90 | 92.12 | 58.76 | -0.022718 |
| 9 | 2015-03-26 | 9 | 48.11 | 44.44 | 22.49 | -0.005035 |
| 9 | 2015-03-31 | 8 | 115.04 | 115.84 | 88.86 | -0.007607 |
| 6-proxy | 2014-04-16 | 7 | 103.75 | 91.04 | 15.13 | +0.014795 |
| 6-proxy | 2014-04-24 | 4 | 47.76 | 41.49 | 36.94 | +0.018536 |
| 6-proxy | 2014-04-29 | 3 | 23.54 | 21.98 | 6.83 | +0.019189 |
| 6-proxy | 2015-03-02 | 57 | 126.93 | 126.23 | 122.72 | +0.004358 |
| 6-proxy | 2015-03-19 | 11 | 70.47 | 64.25 | 53.48 | +0.012034 |
| 6-proxy | 2015-03-26 | 23 | 77.04 | 79.54 | 44.46 | +0.026269 |
| 6-proxy | 2015-03-31 | 13 | 108.68 | 103.49 | 83.16 | +0.020127 |

## Counterexamples and next experiment

- #9, 2015-03-19 S01 CSV prior/cue/target rows 1361/1363/1364 (header line 1). Observed 779.76 ms; repetition 791.98 ms; history predicted 776.62 ms while adding the cue predicted 810.58 ms.
- #6 projection, 2015-03-26 rows 1759/1760/1761. This is the same counterexample highlighted by #6. Observed 1,178.43 ms, repetition 1,178.30 ms, history 1,171.07 ms and history + cue 1,101.78 ms.

The two members of a triple may not be distinct whales; role matching ignores direct-path ambiguity, sound travel to a listener and movement. Positive-return selection remains a limitation. Five and seven dates, several with few observations, are insufficient independent biological evidence. Removing the large date from reported errors cannot address its influence on training. The next decisive comparison is to replay the actual S06 sensor-conditioned #6 membership and features, then hold gates constant one at a time (date coverage and role, horizon, credit/competing-mark screen, history), keeping synchronized source-verified new recipient encounters away from model choice. No sensor substitution was made. Do not revise the discovery table or progress bar.

## Reproduction and credits

Use Python 3, NumPy and SciPy (only imported by the pinned #6 code; no sensor file loaded). Obtain the S01 CSV as described in [S01](../../SOURCES.md#s01-dominica-dialogues) and the two **pinned, reviewed** parent scorers, saving these three files outside the public tree. SHA-256 verification before importing parent scripts or reading data:

| Input | SHA-256 |
| --- | --- |
| [S01 CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` |
| [#9 tempo_forecast.py](https://github.com/hey-dmitri/whales2human/blob/a8fac30f6cfea3253f858316a91ab476deeee608/experiments/tempo_forecast.py) | `5bc8433d073521173f62cb4d41f9a700155a0d9537ab3c3da41bb12033c7e015` |
| [#6 recipient_pace.py](https://github.com/aumkara/whales2human/blob/7af68435636643748274dccdd2a2c33794a0c1c6/experiments/recipient_pace.py) | `2bea8e9cf5f7ac3563fc9d8395ca2e8f76c26dd36da4aa968a29160a014d5bb6` |

From repository root, substitute your local external paths:

```sh
python3 experiments/tempo_sign_bridge.py --dialogues ../inputs/sperm-whale-dialogues.csv --pr9 ../inputs/tempo_forecast.py --pr6 ../inputs/recipient_pace.py
python3 experiments/tempo_sign_bridge_check.py --dialogues ../inputs/sperm-whale-dialogues.csv --pr9 ../inputs/tempo_forecast.py --pr6 ../inputs/recipient_pace.py
```

Expected 54 and 118, 34 exact shared triples, H1 false, H2 true, exact #9 original score reproduced. Independent Decimal/gate recount verifies all 118 projection identities and 92 disputed rows. A separate ridge-augmented least squares calculation independently builds design/response matrices and checks 136 folds, 5,120 baseline, cue and decoy predictions; maximum absolute prediction discrepancy 6.69e-15, coefficient discrepancy 1.92e-15. It verifies the archived #9 event selection using its pinned scorer, not a third reconstruction of that selection. No raw source data distributed. Credits: Sharma et al., CETI and Dominica Sperm Whale Project collection and annotation teams; @aumkara for #6 selection and original tempo study; @hey-dmitri for #9, #1175 and this bridge. All bridge computations and limitations are ours.
