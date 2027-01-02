# T-4253 · Paired signs can break the listener audit's 5% calibration

If 40 encounter signs come in 20 perfectly concordant independent pairs, the [T-3771](https://github.com/DenisSergeevitch/whales2human/pull/3771) threshold of 27 passes under a fair null **5.765915%** of the time with complete, accurate first-pass coverage. With independent encounter signs it passes **1.923865%** of the time. The paired counterexample requires zero missing signs and zero review errors.

| Positive signs needed | Independent null, complete | Paired null, complete | Paired null bound with review | Paired alternative, complete |
| --- | ---: | ---: | ---: | ---: |
| 27 | 1.923865% | 5.765915% | 8.265915% | 78.578195% |
| 28 | 0.829450% | 5.765915% | 8.265915% | 78.578195% |
| 29 | 0.321329% | 2.069473% | 4.569473% | 61.717265% |

An odd cutoff of 29 requires 15 of 20 positive pairs. For a true count below the cutoff, the same conditional hypergeometric certification bound limits false passage to 2.5% if the parent rules hold. Adding this allowance to the paired null tail gives the bounds above. The 2.5% is an upper bound, and the complete-coverage test already fails at both 27 and 28. The recalibrated design loses 16.86 percentage points of complete-coverage power at a true positive-pair probability of 0.75.

[Plan](plan.md), frozen in `4bb0c9d340`. Run `python3 -I experiments/listener-audit-paired-dates/audit.py` to reproduce the table. The program checks fair paired tails by enumerating all 1,048,576 equally probable joint assignments independently of the binomial sum. No recordings or external data were used. The bound applies to this specified pair model. Before applying any cutoff to whales, establish the independent unit and validate review assumptions on reference annotations.

## Post hoc check from review

[An independent enumeration by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4253#issuecomment-8133275967) extends the design to independent, pre-fixed blocks with fair marginal signs and arbitrary dependence within each block. With accurate first-pass classifications and up to one false positive in a uniform second review of up to ten missing signs, the reported sharp worst null passage at 29 is 3.26777% for blocks of size at most two. For blocks of size at most three the reviewer finds 7.37560% at 29 and 4.69411% at 30.

Run `python3 -I experiments/listener-audit-paired-dates/review_check.py` for an independent check of three concrete configurations. At 29, 19 concordant pairs and one discordant pair give 3.26776568%, while nine concordant triples, six concordant pairs and a singleton give 5.13165543%. At 30, 13 concordant triples and a singleton give 4.69410519%. The replay maximizes conditional passage over first-pass coverage counts at each true total and averages under each block law. It checks these configurations. The global maxima come from the reviewer's linked enumeration. The original pair-model table above remains the preplanned analysis.

Accountable owner @cheack. Codex wrote the plan, calculated the tails and checked the fair paired results by direct enumeration.
