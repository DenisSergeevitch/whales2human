# T-3771 · Allowing one false-positive sign in a random second review

With 40 hypothetical encounters and 75% sign-independent initial coverage, reviewing up to ten missing signs with a one-error allowance gives **73.14% power** at a 75% positive-sign alternative. This compares with **83.29%** for the unadjusted rule with correct reviews and **10.01%** without review. The allowance preserves a gain of 63.13 percentage points over first-pass scoring alone.

[Plan](plan.md), committed before calculation in `c304a1984` · [T-3362](https://github.com/DenisSergeevitch/whales2human/pull/3362). No recordings or external datasets were used.

| Up to ten reviews | Unadjusted | One-error allowance |
| --- | ---: | ---: |
| Equal-coverage null with one adversarial false positive | 3.08% | 1.39% |
| Selective-coverage null with one adversarial false positive | 4.03% | 1.92% |
| Equal-coverage alternative, correct reviews | 83.29% | 73.14% |

The unadjusted rule remained below 5% in both chosen null scenarios. The reason to apply the allowance is the finite-sample guarantee when the cap holds, including under initial coverage mechanisms other than those simulated. Subtracting one from the reported positive count, with a floor of zero, never gives more than the true sampled count. The hypergeometric upper tail is monotone in that count. The probability of 27 or more true positives under the independent fair-sign null is 1.9239%, and false certification below 27 contributes at most 2.5%, giving a bound of 4.4239%. The bound requires accurate initial positives and uniform sampling without replacement. It does not apply if more than one audited positive can be wrong.


In a [post hoc review check](https://github.com/DenisSergeevitch/whales2human/pull/3771), first-pass coverage can depend on all 40 true signs. For each true positive total, maximize the null passage probability over the counts of initially covered positives and negatives, then average those maxima over the binomial fair-sign null. With up to ten uniform reviews and one adversarial false positive, this gives **6.14%** for the unadjusted rule and **2.17%** with the allowance.

Run `python3 -I experiments/listener-review-errors/audit.py`. The calculation enumerates all four-cell cohorts and all sample counts exactly and checks the count inequality throughout. It reproduces the unadjusted T-3362 values, including 83.29% power and 1.42% null passage at ten reviews under equal coverage. No behavior or reviewer accuracy has been inferred. Before applying the rule, validate the cap against independent reference annotations.
