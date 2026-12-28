# T-3362 · Random second review for unresolved encounter signs

On 40 synthetic encounters, with equal 75% first-pass scoreability and a 75% positive-sign alternative, a budget of ten random second reviews raises power from **10.01% to 83.29%**. The full-review reference at the same threshold reaches **89.68%**. The audit actually uses a mean of 8.92 reviews, because some cohorts have fewer than ten unresolved signs.

The [plan](plan.md) was committed before calculation. The comparison extends the coverage counterexample in [T-3343](https://github.com/DenisSergeevitch/whales2human/pull/3343) to a way of obtaining new information from unresolved cases. No recordings or external material were used.

| Positive-sign probability | Scoreability for positive / other signs | No reviews | Up to 5 | Up to 10 | Up to 20 | Full review at same threshold | Complete-case test at 5% |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 50% | 75% / 75% | 0.01% | 0.39% | 1.42% | 1.92% | 1.92% | 3.58% |
| 50% | 100% / 50% | 1.92% | 1.92% | 1.92% | 1.92% | 1.92% | 51.83% |
| 75% | 75% / 75% | 10.01% | 56.13% | 83.29% | 89.68% | 89.68% | 85.51% |
| 75% | 100% / 50% | 89.68% | 89.68% | 89.68% | 89.68% | 89.68% | 99.88% |

In the selective scenario every positive is already visible, so the second review cannot add any. The sample still suffices to expose the optimistic complete-case calculation. In the equal-coverage scenario, budgets of 5, 10 and 20 use 4.98, 8.92 and 10.00 reviews on average. Under the selective alternative the corresponding loads are 4.18, 4.99 and 5.00.

## Why the bound applies

Under the sign null the chance that the true positive count reaches 27 is at most 0.019239. If the true count is below 27, the observed positives determine an upper bound on the missing positives under that condition. Sampling without replacement gives the hypergeometric tail, which is largest at that upper bound. Conditional on the entire initial cohort, false certification then has probability at most 0.025. These events give a combined upper bound of 0.044239 for this 40-encounter design. This argument requires independent encounter signs under the sign null and uniform sampling among unresolved encounters. It permits the first pass to favour either sign. The equal-coverage alternative reaches the planned ten-point margin, with a gain of 73.27 percentage points.

The power figures assume correct second-review signs, which would require a reference measurement or annotation that restores missing information. Counting unresolved audited signs as nonpositive preserves the conservative decision if confirmed positive signs are correct, but can lower power. Where signals and movement were never recorded, the second review may be unable to recover the signs. These calculations concern the sign test and give no estimate of a behavioral effect.

Run `python3 -I experiments/listener-random-audit/audit.py`. The code compares exact multinomial weights with a separate sequential probability recurrence, then checks the conditional certification boundary at every compatible first-pass count. There is no simulation error.
