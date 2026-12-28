# What else can a single adjacency bit identify?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Additional proof check before scoring either model plan. Keep every
test in the [original plan](plan.md). No new observation or encounter.
This uses the observable operator approach of [Jaeger (2000)](https://doi.org/10.1162/089976600300015411).
We ask what it recovers given one particular incomplete observation of
a gap. The observer never reports how many starts were missed.

## Prediction

Generalize the same model to K hidden roles. Use the same stationary
retained law for triples and the same unbiased gap audit. Let
G be the matrix of probabilities of selected pairs of marks. If its
rank reaches K, then triples and **all audited adjacent pair masses**
should identify the probability of every finite sequence of marks
with specified numbers of intervening misses. They should also identify
mean coverage. Fail the claim for any admissible mismatch. Abstain
on deficient rank, unknown model order or unsupported eventual detection.
No stability claim for estimated matrices.

Select K rows and K columns giving an invertible square G. Let H_m
insert the observed mark m between the two marks of G. Let A restrict
each pair in G to gaps with zero missed starts, retaining the original
denominator. Test the following reconstruction.

    B_m = G⁻¹ H_m        R = G⁻¹ A
    miss = I − R        observed_m = R B_m

These are operators in a common basis. Entries need not be probabilities.
Neither the miss matrix nor the retained transition needs to be
invertible. Require a transient miss process so its geometric series
converges. Unlike a previous-mark audit, A keeps both endpoints.

## Exact replay

Run `python3 -I experiments/switch-audit/model/operators.py` with
Python 3.12 from the repository root. Use fractions. For the two-role
examples in test 2 of [the first plan](plan.md), combine marks by the
first available report, in order 0,1. For three roles use the following
artificial single-report process to check the algebra.

* True transition rows are (5,2,1), (1,5,2), (2,1,5), divided by 8.
  Report j on transition i→j with conditional probability 3/4 given
  retention, either other label with probability 1/8 each.
* First use retention [1 + ((i + 2j) modulo 3)] / 4 for i,j in 0,1,2.
  Then set every miss matrix entry to 1/12, subtracting it from the
  true transition entry to find the corresponding retained mass.
  This second miss matrix is singular.
* In each case take all labels for both rows and columns. Also collapse
  all reports to one label as a deficient-rank control. Reject a model
  with every step missed, before constructing any retained law.

Build G,H_m,A and the two single-mark marginals from the generator.
Reconstruct using only those tables. With V the matrix whose column
for m is the conditional probability vector M_m 1, compare reconstructed
operators to the corresponding V⁻¹ T V. Compare coverage to direct
stationary retention, all three-symbol word probabilities on the true
step clock including misses, and the mass of each of 0 through 4
misses and a tail of at least 5 between retained starts. Print rank
abstentions and disagreements. Exact equality of operators supplies the
check beyond these finite examples.

Also repeat the similarity test in the first plan with the first
row of S equal to (1/2,1/2), alongside (99/100,1/100). The larger
perturbation asks if the change fraction can differ by at least five
percentage points while both detectors remain better than chance.
Report any failure of positivity, accuracy or separation.
