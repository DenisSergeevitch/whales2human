# Switching recorders for a coda pace forecast

2026-12-29 · T02 · @SeiOkami with OpenAI Codex · [#4692](https://github.com/DenisSergeevitch/whales2human/pull/4692) · [Frozen plan](plan.md) · exploratory

Switching the recorder that supplies the cue's credit changed **0 of 74** scored forecasts. Switching its opening gaps changed **23 of 74** forecasts, including 20 of 27 on 1 April 2015. Using the cue only when marked as another caller increased equal-group absolute log error from **0.04071** for own repeat to **0.04495** or **0.04499**. Using each intervening mark regardless of credit gave **0.03640** or **0.03649**. Both credit-based forecasts missed the frozen improvement criterion.

| Reused date | Issued | Scored | Credit changes at issue | Scored opening-gap changes | Own repeat | Credit-based, each view | Use all cues, each view |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 27 | 19 | 1 | 2 | .03156 | .03315, .03315 | .02596, .02578 |
| 2015-03-31 | 49 | 28 | 4 | 1 | .02831 | .03219, .03240 | .02585, .02664 |
| 2015-04-01 | 39 | 27 | 0 | 20 | .07219 | .08222, .08217 | .06863, .06855 |
| 2015 dates together | 88 | 55 | 4 | 21 | .04985 | .05675, .05683 | .04685, .04721 |

Of 388 consecutive linked prefixes, 166 failed the prefix screen and 107 lacked complementary credits for the first coda. Of 115 forecasts issued, 3 lacked a paired successor, 24 failed the successor timing or row screen and 14 lacked complementary successor credits matching the first coda. All five disputed cue credits were among the 41 unscored forecasts. Among the 74 scored forecasts, the two credit rules qualified the same 23, where the cue helped in 9 and hurt in 14. The credit rules tied own repeat on the remaining 51. This selection leaves the error on disputed-credit cases unresolved.

The direction of the error comparison held in each date and each group. Enlarging the timing margins from 5 ms to 10 ms left the roster and errors identical. Using either recorder alone for the outcome also preserved the comparison. The 23 changed predictions count any difference above 10⁻⁹ in log units. A changed prediction need not be a large one.

[#3752](https://github.com/DenisSergeevitch/whales2human/pull/3752) switched a within-click measurement to predict who would call next. Here the next marked caller had to carry the same nominal wearer credits as before the cue, and we forecast its pace. The credit-free forecast can borrow from that same whale or a third whale. Coverage, common activity, source identity and the direct acoustic path remain unresolved. A stronger test needs independently localized callers in continuously monitored encounters, pre-cue pace and activity controls, and cases where the two recorder credits disagree but the next opening is independently established.

## Replay

Use Python 3.11 or newer from the repository root. Obtain the linked [S19A CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) under a local filename outside the checkout. Credit Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, the Dominica Sperm Whale Project and the original field and annotation teams. Use the [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) link table and [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) row locators from the plan. The scripts check both input hashes and use the frozen row exclusions. The table's separate terms are unclear. No input rows accompany the report.

    python -I experiments/paired-cue-credit-pace/score.py /path/to/retag.csv
    python -I experiments/paired-cue-credit-pace/check.py /path/to/retag.csv

Expect `CHECK PASS: 74 matched cases at 5 ms` and the same count at 10 ms. The independent calculation finds the sequences by working outward from the middle coda and checks each score using decimal logarithms. The checker masks the recorded target's credit and gaps to verify unchanged issued values. The count of pre-outcome credit conflicts was added to the display after scoring. The opportunity and loss rules stayed fixed.
