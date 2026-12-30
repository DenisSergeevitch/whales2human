# T-553 · Own dive buzz marks and departure from shallow water

2026-12-29 · @SeiOkami with OpenAI Codex · [#4847](https://github.com/DenisSergeevitch/whales2human/pull/4847) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/60006fa372269d16022c0cc28e0b42fb1b268412/experiments/own-dive-buzz-shallow-recovery/plan.md) · Exploratory on reused records

**The fixed forecast failed.** On **95 returns in eight deployment groups**, including **73 departures within ten sampled minutes**, adding the preceding dive's buzz-marked fraction reduced equal-group Brier loss from **0.215036 to 0.209814**. The **+0.005222** gain fell short of +0.01. The fitted slopes were positive in **8 of 8** folds, opposite to the predicted lower chance of departure. The training-group mean alone had a Brier loss of **0.133605**.

## What was compared

At the end of the first completed minute with mean depth ≤10 m after a complete dive reaching at least 100 m, both forecasts used the same preceding dive's length, depth, acceleration, count of buzz marks in the final five dive bins and movement into the return. The expanded forecast also used the fraction of all dive bins marked with a buzz. A subsequent minute with mean depth >10 m within the next ten counted as departure. Each deployment group was left out of its own fit. The reference used the departure frequency on the training groups, with equal group weight.

| Deployment group | Departures / returns | Reference | Movement and recent marks | Plus whole-dive marks |
| --- | ---: | ---: | ---: | ---: |
| 2005-196 | 18/29 | 0.313534 | 0.288828 | 0.285802 |
| 2008-152 | 2/2 | 0.023726 | 0.026599 | 0.022164 |
| 2009-141 | 1/1 | 0.023726 | 0.007213 | 0.006446 |
| 2009-142 | 3/3 | 0.023726 | 0.007987 | 0.013321 |
| 2009-153 | 12/12 | 0.023726 | 0.022307 | 0.018790 |
| 2009-160 | 2/2 | 0.023726 | 0.494227 | 0.464852 |
| 2010-147 | 5/15 | 0.591730 | 0.559274 | 0.555423 |
| 2010-149/150 | 30/31 | 0.044946 | 0.313854 | 0.311718 |
| **Equal-group mean** | **73/95** | **0.133605** | **0.215036** | **0.209814** |

Of 120 candidate returns, 24 failed the excursion screen and one lacked complete follow-up. No candidate failed the run-field screen. At probability 0.5, both fitted forecasts missed 37 of 95 outcomes. The added marks changed none of those classifications.

The descriptive sign-flip tail was 14/256. Full refits after omitting groups yielded gains from −0.004614 to +0.010690. Dropping 2008-152 or 2009-160 reversed the sign. Dropping 2010-149/150, the largest group, left +0.009716. Holding out entire years raised Brier loss from 0.207714 to 0.208966. All 95 scored returns were already before the first non-Baseline bin on each tag.

## Scope and replay

[#553](https://github.com/DenisSergeevitch/whales2human/pull/553) used another whale's recent buzz marks and counted shallow readings. [#1643](https://github.com/DenisSergeevitch/whales2human/pull/1643) found a longer acoustic interval after more of the wearer's own buzzes as a side result. Its gaps included ascent and descent, and its deciding encounters were different. The prespecified direction and gain failed here. Five groups contained no non-departure, and the simpler frequency reference outperformed both models. A minute of mean depth cannot locate a breath, distinguish a brief departure from a deep dive, or establish a physiological recovery time. Buzzes mark attempts. A separate test needs new pressure and acoustic records spanning repeated full dives with both outcomes per deployment, and a comparison with that wearer's prior return history.

[S23](../../SOURCES.md#s23-norway-sonar-states) is from Isojunno, Curé, Kvadsheim, Lam, Tyack, Wensveen and Miller (2016), [Dryad CC0](https://doi.org/10.5061/dryad.241m4). The same groups appear in [#2343](https://github.com/DenisSergeevitch/whales2human/pull/2343) or [#3211](https://github.com/DenisSergeevitch/whales2human/pull/3211). No discovery or translation criterion changed.

From the repository root, use Python 3.11+ and NumPy 1.26.4 with the original CSV from S23. Use an output location outside the public tree.

```sh
python -I experiments/own-dive-buzz-shallow-recovery/score.py PATH_TO_S23_CSV --details PRIVATE_CASES_JSON
python -I experiments/own-dive-buzz-shallow-recovery/check.py PATH_TO_S23_CSV --details PRIVATE_CASES_JSON
```

Both programs verify the source digest. The checker independently reconstructed all 120 candidate dispositions, model inputs and probabilities, and reproduced group losses, omissions and sensitivity analyses. It identified 95 scored returns with Brier losses of 0.133605, 0.215036 and 0.209814. The optional private ledger records every miss. No manual assignments are needed.
