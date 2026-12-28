# Independent power check and a sharper lower bound

T-4245 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

A separate Codex calculation [planned here](plan.md) independently
recovers **84,057,030,004** necessary windows under the original
inequalities. A complementary-branch calculation raises this to
**114,063,668,373**. Same pair of synthetic laws, at most three
distinct perfect answers per independent window, both errors
at most 5%. The window budget is fixed or bounded in advance.

## Three inequalities

Let p,q be the probabilities of a leaf under A,B given a window's
marks. The [three-check calculation](../power-plan.md) gives
|p−q| ≤ δ = 9/2²⁴ for any such decision tree. A path through an
adaptive tree specifies its own sequence of queries and answers.
A path ending before three distinct answers gives zero difference.

1. Bound the absolute post-mark contrast ratio on either side by
   r = 9/25. Before a mark, an answer multiplies the absolute ratio
   by at most 11/8. After it the ratio is at most
   (3/20)/(1/2−(3/20)(11/8)r) < r. The boundary ratio starts at
   zero. For the product u of the left and right ratios, the
   conditional probability of a missed start inside a gap is
   (1/4 + λu)/(1+u), with |u| ≤ r². For every allowed λ, this lies
   between a = (1/4−r²/32)/(1+r²) = 4919/22592 and 1/3.
   Mixing over the posterior regime preserves the bounds.
2. On splitting a node of probability p into px and p(1−x) the
   reciprocal sum grows by the factor 1/[x(1−x)], at most
   1/[a(1−a)]. Hence each tree's reciprocal leaf sum is at most
   [a(1−a)]⁻³, also with early stopping.
3. By the arithmetic-geometric mean inequality
   (√p+√q)² ≥ 4√(pq) and 1/√(pq) ≤ (1/p+1/q)/2.
   Thus the loss of affinity is bounded by

       1 − ρ = (1/2) Σ (√p−√q)²
             ≤ (δ²/16) Σ (1/p+1/q)
             ≤ δ² / (8 [a(1−a)]³).

The usual comparison with total variation requires
(1−loss bound)^(2N) ≤ 19/100. The [output](verified.txt)
also gives the intermediate bounds with a = 1/5 and r = 2/5.

## Interleaving windows

Condition on all marks and independent randomization, whose laws
are common under A and B. For each window i and its own local
history h, let V_i(h) be the infimum conditional affinity over
valid continuations in that window. Stopping has value 1.
For any next local check with branch probabilities p_j,q_j,

    V_i(h) ≤ Σ_j √(p_j q_j) V_i(h,j).

At any reached transcript each law's regime posteriors factor
over windows. The choices were functions of revealed information,
and their likelihood carries no extra factor. A backward induction
on the remaining total checks bounds global continuation affinity
below by the **product of the local V values**. At a check in
window i, all other factors remain fixed, and the displayed
inequality bounds the sum over branches. At termination the product
is at most one. At the root each local factor is at least one minus
the stated loss bound. Integrating over the common marks and
randomization preserves the conclusion. This reasoning requires
independent regime draws. It would not follow from independence
only conditional on a common latent regime.

## Replay

Run `python3 -I -B verify.py` from this directory. Standard library
only. [verify.py](verify.py) uses the original two state coordinates
and common integer denominators for all 5,120 leaves on six marks.
It checks all published counts independently of the first program.
For x in (0,1), expand −log x in odd powers of t = (1−x)/(1+x).
The remainder after n terms is at most
2t^(2n+1)/[(2n+1)(1−t²)]. Rational enclosures for logarithms
and square roots give the same integer ceiling at both ends.
The interval checks concern computational precision, not sampling
error.
