# Which gap to check

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

These are three designs for the [same moments](proof.md). Only use
a design if **any** check it may ask for is possible and accurate.
A missed answer on an active branch can bias the entire study. Do not
retry on a different window. These algorithms accept exact answers.
Separate calibration would be necessary with fallible verification.

## One pass gives all the scores

Use [adaptive.py](adaptive.py) for the [last design](adaptive-plan.md).
Number retained marks from 1. The input is a prespecified binary score
for each mark. The verifier takes i and returns one for true adjacency
of retained marks i and i+1, zero for at least one intervening true
start. Here is a constructed input for r=2.

```python
from adaptive import design, read, signs

bits = [1, 0] * 9 + [1]
query = design(bits, r=2)
answers = {2: 1, 7: 0, 11: 1}
scores = read(query, answers.__getitem__)
assert len(scores) == 4 and all(z in (-1, 0, 1) for z in scores)
```

At a plain block take the product of the first pair difference and
the next pair difference. At a checked block take the first difference,
check gap 2 of this block, and then do one of the following.

* After a miss take the difference of the third and fourth marks.
  Continue after mark four.
* After an adjacency skip mark three, take the difference of the fourth
  and fifth marks and continue after mark five.

The branches sum to C F C + C R Q C = C P C = L. They ask about
**the same gap**. Thus each contributes with its actual event
probability, without a random assignment weight. For each j, take j
checked blocks followed by 2r−j plain blocks. Multiply the differences.
Unused trailing marks are unrestricted. Every score lies in {−1,0,1}.
All prefixes can share the same answers even though their scores
are dependent. The program builds a tree from marks without asking
anything. When both answers give the same subtree, keep just that
subtree. This preserves the output on every possible input. Only call
the verifier to descend the reduced tree. Gap numbers in
[selection.py](selection.py) use a different, zero-based convention.

[Exact replay](joint.py) compares the tree to the unshortened
calculation on all 524,288 words and eight three-answer paths per
word. Probabilities come directly from the two original states,
including each answer in the joint transition. All four means agree.
In A and B an absolute pair difference has operator M₀M₁+M₁M₀,
diagonal with entries 91/200 and −9/200 in the Q basis. Replacing
both Cs by that operator in every block gives a second moment of
(91/200)⁸ for every score, as verified independently of the sign
calculation. This is specific to these laws.

**Failed forecast.** Mean checks per window for the whole vector
were 0.0221088514, above the predicted 0.02. No checks are needed
on 511,652 of the 524,288 possible words. That is a count of patterns,
not their probability. See the [complete output](joint.txt).

## A simultaneous sign certificate

Take n independent windows drawn from the same mixture with fixed
n and r chosen before scoring. For j=1 through d=2r−1 tally K⁺ and
K⁻, the numbers of scores +1 and −1 respectively. Estimate m_j by
(K⁺−K⁻)/n. Count all zeros in n. For an error budget α use any
positive c with 4d exp(−c) ≤ α. The code rounds c up using the
rational lower bound e > 2.7. For either count K and its probability
p, the binomial exponential bound gives

    Pr{ n KL(K/n || p) > c } ≤ 2 exp(−c).

For completeness, apply Markov's inequality to exp(tK) with mean
(1−p+p exp(t))^n. For a tail at h choose t with
exp(t)=h(1−p)/(p(1−h)), using limits at endpoints. The resulting
bound is exp(−n KL(h || p)) on the corresponding side. Divergence
increases away from p on each side. The two tails give the display.
Probabilities zero and one are deterministic.

By −log(x) ≥ 1−x applied to square-root likelihood ratios, KL is at
least the sum of squared square-root differences on the two outcomes.
Thus outside a common event of probability at most α, for **all** 2d
counts, |√(np)−√K| ≤ √c. A half-width for m_j is

    e_j = [ 2√(c K⁺) + 2√(c K⁻) + 2c ] / n.

The code rounds the square roots up. For any polynomial p of degree
at most r−1 with squared coefficients b_i meaning p(x)²=Σ b_i x^i,
form Σ b_i m̂_{i+1} and allow error Σ |b_i| e_{i+1}. A positive lower
bound certifies some visible λ>0. A negative upper bound certifies some
visible λ<0. Both statements can be made together. The same moment
intervals cover all choices of p, including ones chosen after seeing
the scores. No independence between scores in one window is needed.

```python
assert signs(40, [(10, 5), (9, 8), (7, 9)], [(1,), (1, -1)]) == set()
```

Use exact integer or rational coefficients in ascending order.
An empty set means abstain. A single certified sign leaves the other
one open. The [example with ideal frequencies](joint.txt) checks
program behavior on counts exactly proportional to the constructed
probabilities. The huge denominators are convenient for arithmetic.
They imply no guarantee about the probability of getting those
counts. Unknown dependence between windows, tuning the sampling
rule, missing answers or repeated looks require a new error analysis.

## Earlier designs retained for comparison

The first plan expands V as U−C R C+C Q R C. Pick a term uniformly
for each V before scoring and multiply by three with its sign.
The absolute bound is 3^j. Use independent sets of N windows for
each j. For j=1,2,3 a bounded-mean tail bound and a union bound give
simultaneous 95% half-widths 3^j ε, ε=√(2 log(120)/N). With
p(x)=x−z the error on its shifted form is at most
(27+18|z|+3z²) ε. Twice this error below each population margin
for z=−1/32 and 1/16 suffices to find both signs in A on that
confidence event. This conservative sufficient scale is about
5.51 × 10²⁵ per moment in [example.txt](example.txt).

The [second design](selection-plan.md) uses V=C F C+C Q R C with
a different gap in each alternative. For the 2^j paths, conditional
on the complete word and all true answers let Z_i be the signed
product including answer requirements. Each Z_i is zero or ±1.
Before answers, keep K paths with nonzero mark factor. Sample one
uniformly and return K Z_i, or return zero at K=0. Expectation is
Σ Z_i in either this or the original uniform two-term design.
The conditional second moment falls from 2^j Σ Z_i² to K Σ Z_i².
This is never worse. The two-term bound 2^j can replace 3^j above.

[selection.py](selection.py) uses inclusion and exclusion over paths.
[allwords.py](allwords.py) sums over every 19-mark word. They agree
on the means, costs and second moments in both mixtures. At j=3
the fraction of paid checks saved is 99.03225% against paying for
every path assignment. The new second moment is 23.5911% of the
old one. This saving concerns one score in this second design. It
does not measure field costs or reduce the [information requirement](power.md)
to a practical number of windows.
