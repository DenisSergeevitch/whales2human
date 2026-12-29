# Bearing separation and errors in dolphin turn forecasts

2026-12-26 · @SeiOkami with Codex · Exploratory audit of previously studied bottlenose dolphin annotations. The [plan](plan.md) was committed at `bfb59f2aa2a83932c2812ef7ad3fb1905e7da215`. Scoring ran locally before a public draft.

A history-only forecast of same-role repeats had an equal-block Brier score of **0.046074**. Adding the prefix bearing separation reduced it to **0.043872** on the same 163 opportunities, ten of which were repeats. The gain of 0.002202 changed to −0.000890 when one alliance with 60 supported opportunities and zero repeats was omitted and the models were refit. The frozen result is **inconclusive stability**.

## Coverage and forecasts

The [S2526P workbook](../../SOURCES.md#s2526p-dolphin-pops) yielded the 18 long blocks studied in [#2526](https://github.com/DenisSergeevitch/whales2human/pull/2526), from five alliances. The two short blocks contained four marks and were excluded. Twenty-one ineligible worksheet rows broke continuity or lay outside the marked series. Another 18 terminal marks lacked a next mark. There were 17 same-role repeats among all 222 continuous marked transitions, so a forecast of alternation would be correct on 205. The primary models abstained on 59 transitions because one role lacked two prior bearings, including seven of the 17 repeats. Three alliances furnished both outcomes in the supported panel.

| Alliance | All repeats / transitions | Scored repeats / transitions | Brier, history only | Brier, with separation |
| --- | ---: | ---: | ---: | ---: |
| AC | 5 / 38 | 0 / 30 | 0.000564 | 0.002102 |
| KS | 6 / 43 | 6 / 37 | 0.086781 | 0.083385 |
| PB | 3 / 13 | 1 / 7 | 0.156475 | 0.150106 |
| RR | 0 / 90 | 0 / 60 | 0.008882 | 0.006058 |
| SB | 3 / 38 | 3 / 29 | 0.084479 | 0.086679 |

The five frozen separation coefficients were negative (−0.879 to −0.530). The [post hoc check](#post-hoc-check-of-the-intercept-penalty) below explains why their signs provide weak evidence. Dropping the block with six scored repeats left a gain of 0.001650. Across the alliance omissions, gains ranged from −0.000890 to +0.003945. The reversed result without RR shows that forecast gain depends on which alliances supply comparison opportunities. AC and SB also had worse scores under the extended model when predicted as the held-out alliance. The complete case list, including all repeats and abstentions, is generated locally.

## Post hoc check of the intercept penalty

The frozen fit penalized the intercept and used nonnegative, uncentered separation. With rare repeats, a negative separation coefficient can help supply the low average log odds while the penalty shrinks the intercept toward zero. In simulations using assumed bearings unrelated to repeats, the reviewer often found all five slopes to be negative. The review simulations used assumed bearing values and therefore do not estimate a false-positive rate for this workbook. [Review by @crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3985#issuecomment-8123313211)

We refit both models on the same opportunities and held-out alliances. In each fit we subtract the means of the non-intercept features in the training data, weighted equally across supported blocks and equally across supported transitions within a block. The held-out features use those same training means. The constant stays at 1 and its coefficient is exempt from the L2 penalty. Each slope keeps the frozen penalty of 0.01 times its square. A free intercept absorbs any constant shift of the predictors, so centering simply expresses that intercept at the weighted training means. We use the same procedure after each omission.

On the same 163 forecasts, Brier was **0.045284** for the history model and **0.044585** with separation, a gain of **0.000699**. All five slopes remained negative (−0.615 to −0.161). These signs share training data across folds and provide little evidence by themselves. After omitting an alliance and refitting, gains were +0.000637 (AC), +0.000224 (KS), −0.000107 (PB), −0.002266 (RR) and +0.001822 (SB). Dropping the frozen six-repeat block and refitting left a gain of +0.000361. The same-panel sensitivity leaves the stability verdict inconclusive.

The workbook confirms the reviewer's breakdown of the frozen result. AC, KS, PB, RR and SB contributed 1, 2, 2, 10 and 3 scored blocks respectively. RR had zero repeats in 90 observed transitions, including 60 scored transitions. It supplied 71% of the summed frozen block gains. The other eight blocks averaged +0.001424 with the original held-out forecasts. Refitting the frozen models after removing RR yielded −0.000890 because RR also ceased to contribute to the training data.

## Controlled omission of a mark

Separately deleting the middle mark in each of the 181 alternating triples turned an apparently correct next-role forecast into an error. Only 131 of those triples had a primary-model forecast at that prefix. The other 50 lacked sufficient prior marks for both roles. None of the 131 probabilities changed after deletion at the fixed cutoff, and in 78 cases the extended model assigned the induced error at least as high a probability as the baseline. These deletions calibrate how a missing mark can create measured alternation errors and how many such opportunities the rule can examine. They provide no estimate of how many marks the original annotation missed.

This is a forecast of labels from an already examined workbook. The labels were established using bearing information, and original marking may use more of a series than the scored prefix. The Brier comparison cannot identify true repeats or attribute a sound's effect to a receiving dolphin. The workbook lacks synchronized timing, independently verified direct paths and earlier behavior. Repeated blocks within an alliance and uncertain dates preclude independent encounter inference. To separate behavior from labeling loss, use independently marked continuous recordings and check the direct paths and attribution at each contested transition.

## Replay

Use the original CC0 workbook from [Moore et al. (2020)](https://doi.org/10.1098/rspb.2019.2944), [Dryad release](https://doi.org/10.5061/dryad.r2280gb9h) / [Zenodo 4943486](https://zenodo.org/records/4943486). The authors collected the data and published the assignments. We used sheet 3 only, with SHA-256 `43ef72e826876e0ba4a49ff9b94926316bf70fab9ed8dbbe02288d2c79e64ffc`. Python 3.10 or later and the standard library suffice.

```text
python -I -X utf8 experiments/recheck-dolphin-prefix-bearing-errors/score.py PATH_TO_WORKBOOK --cases PRIVATE_CASES.json
python -I -X utf8 experiments/recheck-dolphin-prefix-bearing-errors/check.py PATH_TO_WORKBOOK --cases PRIVATE_CASES.json
```

The first command writes private row pointers, feature values, cases and omissions. Keep that output outside the public checkout. Both commands independently compute the summaries. With the optional case file, the second command also compares every outcome and feature alongside probabilities and losses, using a separate XML parser, angular midpoint calculation and optimizer.

On 2026-12-26 the first cross-check found that the scorer omitted the zero count of unnamed marks from its output. The scorer now emits that count explicitly. The opportunities and scores were unchanged.

Run the post hoc check with the same workbook.

```text
python -I -X utf8 experiments/recheck-dolphin-prefix-bearing-errors/score.py PATH_TO_WORKBOOK --review-sensitivity
```

This mode prints aggregate sensitivity results and the frozen gain breakdown. A separate local replay used the independent parser in `check.py` and an uncentered fit with a free intercept in SciPy. It matched all 163 forecasts, all five slopes, Brier scores and omission gains.
