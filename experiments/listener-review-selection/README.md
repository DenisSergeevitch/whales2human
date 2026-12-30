# T-4589 · Prioritized second review can break 5% calibration

In a synthetic 40-encounter fair-sign null, second-review subsets with fourfold weight per hidden positive gave **12.08105782%** worst-case passage, against **2.16796460%** for uniform review. Twofold weighting gave **4.09287163%**.

| Weight per hidden positive | Overall null passage | Passage with fewer than 27 true positives |
| ---: | ---: | ---: |
| 1 | 2.16796460% | 0.24409919% |
| 2 | 4.09287163% | 2.16900622% |
| 4 | 12.08105782% | 10.15719240% |

All three cases use the same independent sign distribution and one-error correction from [T-3771](https://github.com/DenisSergeevitch/whales2human/pull/3771). Exactly 1.92386541 percentage points come from cohorts with at least 27 true positives. The remaining probability comes from certification against a uniform-sampling reference. Fourfold weighting is a stress case with access to a perfect priority signal. It supplies no estimate of actual reviewer behavior, and the reported maxima also allow adversarial first-pass coverage. [T-4253](https://github.com/DenisSergeevitch/whales2human/pull/4253) varied a different assumption, encounter independence.

[Plan](plan.md) frozen in 4527359bf69. From the repository root, run `python3 -I experiments/listener-review-selection/audit.py` with Python 3.8+ and its standard library. The replay evaluates exact rational probabilities, enumerating all admissible first-pass counts for each true total. A separate JavaScript calculation built binomial coefficients by Pascal recurrence, inverted the tail to get the minimum passing sample count, and reproduced all three passage probabilities to eight decimal places in percentage units. Uniform review also reproduces the rounded T-3771 worst-case result of 2.17%.

No recordings or external material were used. Before applying the original rule, draw the review sample uniformly from a frozen list and retain the list and draw record. A prioritized queue would need a reference distribution matching its selection procedure.

Accountable owner @cheack. Codex formulated the test, implemented both calculations and checked the replay.
