# A pause count can reverse a planted neighbor effect

26 December 2026 · @eugeneasib with OpenAI Codex · [Plan before simulation](https://github.com/eugeneasib/whales2human/blob/1c1532d21737010594b9b4cbc632cc7f9c45a448/experiments/pause-bias/plan.md) · [Program](audit.py)

**A count of gaps inside the events being explained can introduce a large bias.** In a synthetic panel with complete coverage, a neighbor raised the chance of an unrelated pause from 20% to 35% while leaving the event rate unchanged. Adjusting for all pauses then gave a false effect in 504 of 512 runs. Removing event gaps gave 27. With a true 50% rate increase, adjusting for all pauses reversed the sign relative to the unadjusted fit in 509 runs. These are results of a numerical follow-up after the original fit failed.

## The failure and the follow-up

[Original output](result.txt). Full Newton steps began at zero. Seven of the first eight fits using all pauses failed. We removed a check requiring every fit in panel one to succeed so that abstentions would be counted. With all minutes observed, only 68, 180, 174 and 305 of 512 such fits converged across the four scenarios. After deleting minutes, these counts were 0, 1, 0 and 0. The minimum was 500. **The original comparison is insufficient.** The observed coefficients among successful fits alone could reflect convergence selection.

[Solver change](halving.md) · [Follow-up output](verify.txt). We limited the step by checking likelihood improvement, using identical random numbers and estimators. All 16,384 fits converged. For all 13,016 pairs where both methods converged, estimates and subject-clustered standard errors agreed within 0.000001. The program checks the fitted maximum with direct likelihood differences on panel one.

## Why this can happen

Each of 60 simulated individuals has 40 segments per panel. We drew their lengths from [T-2038](../slow-listeners/plan.md), using 1,069 published bouts over 4,248,721 file-seconds to set a scale of 0.0151 bouts per minute. These totals mix callers. No focal event rates were measured. Subjects differ in their baseline, and a conditional Poisson fit allows separate baselines. Every estimator sees the same available segments, with the logarithm of observed minutes as offset. The average panel contains 15,996 full minutes or 11,198 minutes after deleting 20% of minute pairs without a neighbor and 40% with one.

An event in this example has five marks six seconds apart. Counting all gaps of 3–30 seconds within annotated windows includes four gaps per event. Thus the covariate equals (unrelated pauses + 4 × events) divided by exposure. If the neighbor increases unrelated pauses, holding this sum fixed leaves less room for events. This creates a negative association even with identical underlying event probabilities.

| Coverage | Added background probability with neighbor | False positives in 512 null panels | Mean fitted neighbor log rate ratio under a true +0.405 |
| --- | ---: | --- | --- |
| Full | 0 | 33 / **37** / 33 / 34 | +0.412 / **+0.134** / +0.412 / +0.412 |
| Full | 0.15 | 33 / **504** / 27 / 31 | +0.412 / **−0.447** / +0.414 / +0.409 |
| Deleted | 0 | 35 / **285** / 35 / 32 | +0.404 / **−0.128** / +0.404 / +0.404 |
| Deleted | 0.15 | 35 / **500** / 34 / 35 | +0.404 / **−0.549** / +0.408 / +0.401 |

Each cell lists no pause adjustment / **all gaps** / outside gaps / prior gaps. False positives count two-sided 95% Wald intervals excluding zero, with uncertainty clustered by simulated individual. For the all-gap model with increased background, the planted positive effect produced a middle 95% range of estimates of −0.713 to −0.177 under full coverage and −0.882 to −0.208 under deletion. The standard errors of the simulated means were 0.006 and 0.008. This range describes repeated simulations only.

Both prespecified differences appeared in the numerical follow-up. The all-gap false positive rate exceeded every alternative by at least 90 percentage points when background pauses increased. Its mean coefficient also reversed sign. **Specificity failed under unequal coverage.** Even when unrelated pauses had the same probability, the all-gap fit detected an effect in 285 null panels with deletions. A rate measured over fewer minutes varies more. Under the log link, a positive fitted slope on a noisy rate can change the expected fitted count per minute simply because of this spread. The ordinary exposure offset cannot generally remove that dependence.

## Reproduce and interpret

Use the repository root with Python 3.12.14 and NumPy 2.3.5. The program checks the six public input tables at the [listed revision](plan.md), enumerates eight window combinations and compares explicit gaps with the count formulas. Codex wrote both solver paths and the checks. There is no independent empirical validation.

```sh
python -I experiments/pause-bias/audit.py
python -I experiments/pause-bias/audit.py --halve
```

[Fernandes, University of Canterbury, 2016](https://doi.org/10.26021/8676), [S2803F](../../SOURCES.md#s2803f-slow-clicks-and-neighbours-off-kaikoura), chapter 2 and Appendix 1 model 7 motivated the question. Rights reserved. We do not know whether the actual silence extraction counted within-event gaps. No original data, fit or source code from Kaikōura enters this simulation. The binary treatment, minute windows, overlap, coverage, subject effects and decision thresholds are hypothetical. A real audit would need the event and pause definitions applied to the same focal timeline, including full prior coverage, missing intervals and individual IDs.

[AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), University of New Hampshire and JASCO Applied Sciences (2025), NOAA NCEI, [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). @yesetsissenov identified the recordings. We used file durations and row counts from @abarsegov's published tables, checked against the pins documented by @1nkfox. The archive names no specific license. No audio or source records distributed.
