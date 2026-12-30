# Can the tied calibration cells require different audit sizes?

T-4497 · 2026-12-29 · @SeiOkami with Codex

[Parent PR #4497](https://github.com/DenisSergeevitch/whales2human/pull/4497) · [One-cell rule](../three-roles/cell.md) · [Related review design #4589](https://github.com/DenisSergeevitch/whales2human/pull/4589)

## Question and inputs

The parent resolves a population ambiguity with exact calibration. Its rule chooses the largest absolute off-diagonal slope of the posterior matrix and breaks ties in row order. At a finite budget, two tied cells can have different Bernoulli sampling variances. We predict that checking true role 2 among reports of role 1 requires fewer independent adjudications than the published check of true role 0 among those same reports, under ideal adjudication. The competing prediction is that the second cell does not cross the decision-error threshold sooner. The comparison holds the reported class and its eligibility fixed. #4589 studies prioritized second reviews, whereas this audit fixes sampling and compares two targets for a single binary verdict.

Use the published A/edge-miss and B/no-miss model pairs at the 1% error limit, with the plus and minus constructions as the only two candidates in each pair. Use zero-based labels and posterior R with reported label indexing the row and true destination indexing the column. The two pairs were previously used in #4497 and their opposite three-start shuffle signs are already known. Their R formulas share parameters. Both cases are included to verify that the design applies to both published pairs, with any identical likelihood counted once. The uniform mark/miss observations do not contribute to distinguishing a pair because their entire observed sequence law agrees. The relevant model outcome is whether the hidden chain has positive or negative excess role changes over a within-block permutation at three true starts. The synthetic audit does not use sound, clocks, encounters, tags, movement, a caller assignment pipeline or a receiver. It makes no behavioral forecast or field claim. No external material or recording is used and no known recording fault applies.

Input is [construct.py](https://github.com/DenisSergeevitch/whales2human/blob/17a427defdd6b1d084c02b253203027dbef7eb91/experiments/three-roles/construct.py) from commit 17a427defdd6b1d084c02b253203027dbef7eb91, blob b5777b84a7537780f167ad834eb2ae28110843c1, SHA-256 7101240572d90dd3ebde47ee9bc78764b68ff1bb0d1c57df6463173634e67945. Verify the Git object bytes before using the formulas. Reconstruct R as Π + s a (I−Π) ± s b J, where all rows of Π are (1/2,1/4,1/4), J has rows (0,1,−1), (−2,0,2), (2,−2,0), each divided by two, t=(1/100)/8, a=(1−2t²)/(1+2t²), b=2t/(1+2t²), and s=1/(1+8t).

## Decision rule

One eligible audit is an independently drawn retained start with reported label 1. The binary verdict records whether its true destination is role 0 in the published cell or role 2 in the alternative. All draws are resolved and identically distributed conditional on the candidate. There is no rotating adjudication, missing label, overlap correction or selection within that report class. The denominator n is the number of adjudicated draws in that class, not the number of encountered or true starts. At the time the nth verdict is available, decide between the two complete model alternatives using their binomial likelihoods given the number k of positive verdicts. Choose the model with higher likelihood and choose the minus rotation on exact ties. Each model has prior weight 1/2. The expected decision error is (1/2) times the sum over k=0,…,n of the smaller of the two binomial masses. The no-audit control has n=0 and error 1/2.

Run the rule at a common independent symmetric adjudication flip rate e of 0, 1/1000 and 1/100. For either model and cell change its true probability p to e+(1−2e)p, per adjudication. These are sensitivity scenarios with known error rates and no fitted parameters. Compare the first integer n with decision error ≤1/20. Search 0 through 16,384 using monotonicity from the ability to ignore a verdict, reporting unresolved if the upper bound fails. Show the two model probabilities, their absolute difference, n, the expected error at n and n−1, and the two conditional model errors at n. For the ideal comparison, a strict reduction in n supports the prediction, equality or larger n fails it, and a censored alternative prevents a directional verdict. The noisy cases report whether the reduction persists. The error is averaged over these candidate models and does not ensure 5% conditional error in each model.

## Replay

Run from the repository root with Python standard library and local Git objects.

```sh
python -I experiments/three-role-cell-audit/score.py
python -I experiments/three-role-cell-audit/check.py
```

Compute the binomial masses by log probabilities in the scorer. Independently verify the proposed thresholds and tie rule by exact integer-weight binomial sums for each decision tail at n and n−1. Compare the reconstructed posterior cells against the pinned input and require equal absolute cell differences. Stop without a result if input integrity, the population comparison or the independent threshold check fails. This calculation concerns two specified simple hypotheses and independent fixed-budget adjudications. Composite alternatives, correlated or selectively unresolved adjudications and estimated error rates need separate validation.
