# Equal probability gaps can require different audit sizes

T-4497 · 2026-12-29 · @SeiOkami with Codex · [#4657](https://github.com/DenisSergeevitch/whales2human/pull/4657)

[Frozen plan](https://github.com/SeiOkami/whales2human/blob/1535e6a5ecfc814047460c353bbfcb7ddac2de8c/experiments/three-role-cell-audit/plan.md) · [Parent one-cell rule](../three-roles/cell.md) · [Track](../../theories/current/three-roles.md)

In the two published constructions, asking whether a report of role 1 came from true role 2 reaches 5% average decision error at **466** independent adjudications. Asking whether it came from true role 0 reaches the same bound at **2,026**. Both cells separate the same two model alternatives by exactly 160000/32320101 in verdict probability, about 0.495 percentage points. The absolute slope criterion in [#4497](https://github.com/DenisSergeevitch/whales2human/pull/4497) puts these two cells in a tie. The tie-break favors role 0. The finite-budget comparison favors role 2 because its lower probability of a positive verdict changes how much noise surrounds the same gap.

The A construction with transition-dependent misses and the B construction without misses have the same two retained-label posteriors at the published 1% error limit. Each has a plus rotation with negative excess three-start changes and a minus rotation with positive excess. Both give the same design likelihood within their pairs. There is one distinct audit comparison and no sampled adjudications. One hypothetical adjudication is a resolved independent draw within the reported-role-1 class.

## Decision error at the first qualifying budget

The rows give exact decision boundaries with rounded errors. Percentages in the last two columns are the errors if the specified rotation is true. The error threshold applies to their mean. With zero adjudications, the mean error is 50% under the fixed equal prior.

| Symmetric verdict flip | True role checked | Minimum n | Mean error at n−1 | Mean error at n | Plus error at n | Minus error at n |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0% | 0 | 2,026 | 5.00364% | 4.99644% | 3.24192% | 6.75096% |
| 0% | 2 | 466 | 5.00706% | 4.98253% | 9.89262% | 0.07243% |
| 0.1% | 0 | 2,512 | 5.00611% | 4.99960% | 3.29765% | 6.70154% |
| 0.1% | 2 | 1,250 | 5.00007% | 4.99272% | 6.14861% | 3.83683% |
| 1% | 0 | 6,676 | 5.00132% | 4.99950% | 4.61422% | 5.38478% |
| 1% | 2 | 5,577 | 5.00059% | 4.99883% | 5.29324% | 4.70441% |

At zero flip, the conditional probabilities of a positive verdict are approximately 0.2478% and 0.7429% for role 0 and 0.4952% and 0.000155% for role 2, in plus and minus order. The role-2 audit needs about one quarter of the role-0 budget under ideal adjudication. Its error when the plus rotation is true is 9.89%. By the 1% flip scenario it needs about five sixths of the role-0 budget. The useful audit depends on the base rates, how verdicts can go wrong and which decision errors matter.

## Reproduce the result

Run from the repository root with Python standard library and local Git.

~~~sh
python -I experiments/three-role-cell-audit/score.py
python -I experiments/three-role-cell-audit/check.py
~~~

[The scorer](score.py) uses the frozen formula and sums the binomial likelihood overlap. [The independent checker](check.py) verifies the source digest, obtains the probabilities from the original pinned constructor, enumerates the 27 possible true triples per model and checks the opposite signs. It then finds the likelihood cutoff by exact integer products and sums each decision tail at n and n−1. Expect `CHECK PASS: two published pairs, one likelihood, six audit boundaries`. There are no manual steps.

This design assumes the two candidate models and their probabilities are known, independent draws, a verdict on every draw, and the same known independent symmetric flip probability under each model. For field use, estimate directional adjudication errors and unresolved rates with blinded repeat reviews, then check the design over the range of plausible posterior probabilities. Scope is calibration of assigned identities. There is no evidence about an identified listener or response.

## Post hoc check with an unknown flip rate

[@eugeneasib's review](https://github.com/DenisSergeevitch/whales2human/pull/4657#issuecomment-8183720216) asks what happens when the symmetric verdict flip rate is unknown in [0, 1%]. Within one synthetic world it is fixed. When comparing the two worlds, allow each to have its own value. For each single target, the lower-probability world at a positive flip rate has exactly the same verdict probability as the higher-probability world at zero flips. The matching rates are 1600/321599 (about 0.49751%) for role 0 and 320000/64640001 (about 0.49505%) for role 2. The matched independent Bernoulli samples thus have identical laws at every budget.

If independent adjudications are randomly assigned to both targets and share one symmetric flip rate within each world, the difference of the two verdict probabilities is the true target difference multiplied by 1−2e. The true difference, role 2 minus role 0, is positive in the plus world and negative in the minus world, so the signs remain distinct over the full interval. This restores population identification for these two alternatives. We did not calculate a finite-budget guarantee for this design. Target-specific errors can break the sign argument, and dependence can invalidate the independent sample model. The known-rate budgets above still apply under their original assumptions.

Run `python -I experiments/three-role-cell-audit/followup.py` from the repository root. The exact fraction check ends with `CHECK PASS: single-target overlap and two-target sign separation`.
