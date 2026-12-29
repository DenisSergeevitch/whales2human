# Independent check by signed events

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

A second Codex process developed this event calculation from the [plan](plan.md), independently of the companion implementation. It also suggested the split of binomial weights by parity used in the [budget plan](budget-plan.md). The checks below use constructed laws only. The original marks, missed transitions and gap answers are the inputs on the observable side. No sign, eigenvalue or predicted moment is supplied to that calculation.

## What is summed

Let X be the binary score of a recorded mark. Let Aᵢ be 1 for verified adjacency of retained positions i and i+1, 0 for at least one intervening missed start. Number positions from 1 within each term of an expansion. Use these three signed blocks.

| Block | Retained positions | Signed contribution |
| --- | ---: | --- |
| Plain | 4 | (X₁−X₂)(X₃−X₄) |
| Checked, first alternative | 4 | (X₁−X₂)(X₃−X₄) 1{A₂=0} |
| Checked, second alternative | 5 | (X₁−X₂)(X₄−X₅) 1{A₃=1} |

A checked block is the **sum** of its two alternatives. The starting position of each subsequent block follows the length chosen in that term. When comparing terms on the same long window, unused trailing marks are unrestricted. A plain block is the expansion of C². The alternatives correspond to C F C and C Q (I−F) C, respectively. Their sum is V in the plan. Each adjacent pair of differenced marks must be unequal to have a nonzero product. In the five-position term sum over both possible values of X₃.

For j from 0 to 3 concatenate 4−j plain blocks and j checked blocks. Distributing the sums gives 256, 768, 2,304 and 6,912 signed words respectively, including their specified answers. Maximum lengths are 16, 17, 18 and 19. Every word calls for exactly j checks. The code counts these terms explicitly and uses distributivity to evaluate their probabilities without generating irrelevant complete words.

The planned implementation assigns alternative audit patterns before looking at marks or answers. This is a sampling rule for an unweighted randomization over alternatives with a fixed multiplier. Choosing a pattern after seeing marks and applying the same multiplier can change the expectation. The impossibility argument below has **no such restriction**. It even allows choosing queries after seeing all marks and earlier answers.

## Event probabilities from the true chain

Use true-state stationary masses proportional to (P₁₀,P₀₁). Weight those masses by the transition probabilities of a detection of either mark, sum over departing states and normalize. This gives the distribution of the state immediately after a stationary detection, just before reading the scored word. The first mark can follow any number of misses.

Work backwards from a terminal payoff of one in both states. If v is a suffix payoff, u is the expected payoff on first seeing the required mark x. Write bᵢ for the sum over arriving states t of Dₓ(i,t) vₜ. Conditioning on the first true transition gives

    u₀ = b₀ + F₀₀ u₀ + F₀₁ u₁
    u₁ = b₁ + F₁₀ u₀ + F₁₁ u₁.

For an unrestricted transition to the next mark, use u. For verified adjacency use b. For verified failure use F u. The latter requires a miss before restarting the unrestricted wait. These are **joint** probabilities, with no division by the probability of an answer. Scalar elimination computes u using exact fractions. Accumulate the signed suffix payoffs before prepending the preceding block. Finally average over the initial state distribution. This completes the left side.

Only then does a separate function compute the right side. It obtains q as det(D₀+D₁)/det(I−F), computes the stationary one-mark and two-mark probabilities by the two-by-two adjugate formula and uses λ = 1−P₀₁−P₁₀. All comparisons are exact.

## A lower bound for any fixed audit budget

For the uniform Q and mark operators of the [example](plan.md), let F have diagonal entries 1/8+λ/2 and off-diagonal entries 1/8−λ/2. For −1/4 ≤ λ ≤ 1/4 these entries are nonnegative and every row sums to 1/4. For either mark, each entry of F Mₓ is at most (1/4)(2/5) = 1/10, the minimum allowed entry of Mₓ here. Hence Dₓ = Mₓ−F Mₓ is nonnegative. P = F + (3/4) Q is positive and its second eigenvalue is λ. Both the retained stationary row and all unrestricted mark operators are constant in λ. Each component has k = −9/400.

For a specified marked word, an unchecked transition has operator Mₓ. An answer of adjacency replaces it by Dₓ, and failure replaces it by F Mₓ. Each replacement is affine in λ. A transcript with b or fewer distinct checks therefore has a probability polynomial of degree at most b. This reasoning uses only exact answers about the gaps, with no other clock or hidden-state measurement.

Adaptation does not raise that degree. Condition first on any external random seed independent of the regime. For a fixed marked word and a complete transcript of answers the decision rule fixes the queried positions. An inconsistent transcript has probability zero. A repeated query at an already verified gap adds no information. Summing over consistent transcripts and integrating over the seed preserve agreement. Thus even a policy given **all** marks and allowed to choose each next query after previous replies cannot distinguish mixing laws with the same first b moments in this family. This holds for every finite word length under the same retained-window sampling law.

Put n=b+1. For i=0,…,n take λᵢ=(2i−1)/(8n+8). Split the weights binom(n,i) by even and odd i, dividing each group by 2^(n−1). Each group has mass one, by evaluating (1+x)ⁿ at x=1 and x=−1. For any polynomial g of degree less than n their expectation difference is

    Σᵢ (−1)ⁱ binom(n,i) g(λᵢ) / 2^(n−1) = 0.

Indeed the numerator is the nth forward difference up to sign and each difference lowers polynomial degree. For g(λ)=λⁿ that numerator is nonzero. When n≥2 the even group has both signs and the odd group only positive values. For zero checks one may reuse the n=2 pair. For n=2r−1 each group has r visible values and no policy with at most 2r−2 checks can always decide if both signs occur.

For n=4 the even group has (−1,3,7)/40 with probabilities (1,6,1)/8, the odd group (1,5)/40 with probabilities (1,1)/2. The common raw moments of degrees 0 to 3 are 1, 3/40, 13/1600 and 63/64000. The determinant formed from raw moments of degrees 1 through 3 is positive, 1/128000. With the plan's moment weight it is k⁸/128000. One mixture contains a negative visible component even though the determinant is positive and *every* law with up to three checks agrees.

## Replay

```sh
python -BI experiments/regime-audits/events.py
```

Python 3.12.14, standard library only. [Output](events.txt). The 36 laws from the grid include six with q=0 and 15 with k=0. Twelve have all four moments nonzero. We also checked the four original components, both endpoint laws at λ=±1/4 and the 75 entries from the even and odd constructions for n=4 and n=3,5,…,15. This counts repeated parameter values across constructions. All 468 equalities across 117 entries held exactly. The lower bound is for the specified observation model and gives no conclusion about unobserved animal behaviour.
