# T-4253 · Selecting an apparent listener on a paired date

Choosing between two candidates on a previous synthetic date raised passage under a fair null to **17.876556%**, versus **2.069473%** using either a separate screening group or a prespecified candidate. Each rule needed at least 15 wins in the same 20 independent evaluation groups. At the primary copy probability of 3/4, the paired screen selected a positive screening sign in 3 of 4 possible sign configurations. Its selected evaluation sign was positive with probability 5/8. Either control's evaluation sign was positive with probability 1/2.

[T-4253](https://github.com/DenisSergeevitch/whales2human/pull/4253) studied copying a single fixed candidate's sign. Its proposed cutoff of 29 of 40 dates equals 15 of 20 pairs under perfect copying. With 40 independent fair date signs, the 29-date cutoff passes 0.321329% of the time. Here we introduce a choice between two candidates and keep one evaluation date per pair. All signs are observed and accurately scored.

| Probability of a candidate's sign copying across dates | Paired screen, 15/20 | Each control, 15/20 | Paired screen, 15/19 | Each control, 15/19 |
| --- | ---: | ---: | ---: | ---: |
| 1/2 | 2.069473% | 2.069473% | 0.960541% | 0.960541% |
| 3/4 | 17.876556% | 2.069473% | 10.397245% | 0.960541% |
| 1 | 61.717265% | 2.069473% | 46.542429% | 0.960541% |

The 19-group comparison deletes any one of the exchangeable pairs at the original cutoff. There are no missing signs, review errors or exclusions in the primary panel. The rates integrate over all sign assignments, with no sampling error. For a fixed candidate with a hypothetical independent win probability of 3/5 or 3/4, the 15-of-20 test passes 12.559897% or 61.717265% of the time. Those are design illustrations without an empirical effect estimate.

## Replay

[Plan fixed at cb2f796f880c6fc99fc9b37be37483b306ab4c4f](https://github.com/SeiOkami/whales2human/blob/cb2f796f880c6fc99fc9b37be37483b306ab4c4f/experiments/paired-date-listener-selection/plan.md). Run with Python 3.11+ from the repository root. No external inputs are required.

```sh
python3 -I experiments/paired-date-listener-selection/audit.py
python3 -I experiments/paired-date-listener-selection/check.py
```

The first command gives exact fractions. The checker verifies the frozen plan's SHA-256, builds the sign-state law independently and matches all 21 tails by count convolution. Expect `CHECK_PASS: 21 exact tails, COUNTEREXAMPLE`. The initial run hit a Python 3.11 percentage-formatting error. The fix converts fractions to floats only for display, with exact fractions retained through calculation and comparison.

[T-4290](https://github.com/DenisSergeevitch/whales2human/pull/4290) examined precision after refitting a fixed-recipient forecast. This result isolates the risk of naming the recipient using associated outcomes. It supplies no estimate of candidate dependence, source-assignment error or listener behavior in recordings. For the prospective grouping and assignment checks see the [track note](../../theories/current/paired-date-listener-selection.md).

@SeiOkami with Codex. Codex designed the audit, implemented the exact tails and verified them by separate enumeration.
