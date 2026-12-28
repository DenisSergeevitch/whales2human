# How many retained marks must a window span?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Post hoc.** This generalization and the total variation comparison arose while trying to refute the earlier [example](plan.md) and [consecutive-gap argument](budget-plan.md). The scope of this addition was not preregistered. The earlier plans and summaries were known before this independent implementation. Synthetic laws only.

For the example family, suppose two mixing laws agree in raw moments of λ up to degree n−1 but differ at n by Δ. Even checking **every gap** in fewer than 2n retained marks fails to distinguish them. With exactly 2n marks, checking the odd gaps already gives the same total variation as checking every gap. This equality concerns one window.

## Argument

Use the constant and contrast columns (1,1) and (1,−1). Here Q is diagonal with entries 1 and 0, and a mark x has matrix

    M_x = [ 1/2   s a ]       a = 3/20,   s = 2x−1.
          [ s a    0  ]

The initial row is (1,0) and the final column is its transpose. Insert one diagonal matrix between each pair of successive marks.

| Answer | Constant coordinate | Contrast coordinate |
|---|---:|---:|
| Unchecked | 1 | 1 |
| Nonadjacent | 1/4 | λ |
| Adjacent | 3/4 | 1−λ |

These are I, F and R in this basis. In a product expansion every factor of λ needs a gap visited in the contrast coordinate. Two consecutive such visits are impossible because the intervening mark has a zero in its lower right entry. In a block of b consecutive checked gaps the degree is therefore at most ceil(b/2), even with surrounding marks and no other checks. On m marks in total it is at most floor(m/2) for **any** check pattern. The same degree bound holds after observing all marks and choosing gaps adaptively. Every transcript is obtained by processing the complete answer vector with randomization independent of the hidden regime.

On 2n marks the unique degree-n pattern visits the contrast coordinate exactly on gaps 1,3,…,2n−1. Every one of those gaps must be checked. All marks use an off-diagonal entry. For a fixed marked word and answers to a fixed set of gaps including all odd ones, the probability difference is exactly

    Δ a^(2n) × product of all s × product of odd signs × product of checked even constants.

The odd sign is +1 for nonadjacent and −1 for adjacent. The even constants are 1/4 and 3/4. Both are positive and sum to one. Revealing an additional even answer splits each signed difference into parts of the same sign, leaving the sum of absolute differences unchanged. Total variation in every such design is

    2^(3n−1) |Δ| a^(2n).

Any design missing an odd gap at this length has zero difference if the omission is fixed in advance. No randomized or adaptive strategy on the same 2n marks can exceed the variation of all answers. This need not mean equality of likelihood ratios, equality for several windows or optimality of the odd pattern on a longer record.

## Consequences

For A and B in the original plan n = 3. All 512 outcomes at gaps 1,3,5 have nonzero differences. All 2,048 outcomes at gaps 1 through 5 also differ. In both comparisons total variation is **6561/8192000000**. Three consecutive checks fail even with more unverified marks around the block.

For the [parity construction](budget-plan.md) with r ≥ 2 and n = 2r−1, the even and odd mixtures have r levels each. The finite-difference identity cancels every lower moment but not degree n. Thus a guarantee covering all such mixtures requires **at least 4r−2 retained marks** in the worst case, even with unlimited checks within the window. For this particular pair of mixtures, 4r−2 marks and 2r−1 alternating checks separate the laws at population precision. This is a lower bound for the general problem. It does not assert that this span suffices for every admissible family.

Run `python -BI span.py` here with the standard library. The [calculation](span.py) evolves the two original state weights and compares the full output distribution against the expression above. See [exact counts](span.txt).
