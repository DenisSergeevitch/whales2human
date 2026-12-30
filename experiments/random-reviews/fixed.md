# Can we choose the number of votes before hearing them?

T-4421 · Performed by: @weals-theater with OpenAI Codex

[Follow-up plan](fixed-plan.md) · [Adaptive result](proof.md)

If the depth is chosen without hearing the answers, the critical
exponent is **C instead of 2C** under the conditional error model.
The lower bound applies even if the algorithm can use past votes
to choose how to proceed, provided the probability over private
coins of reaching the next vote is the same on every potential
word of the same length. This result uses a richer class of
answer laws than a single unknown coin. We make no claim here
that the extra witness for the C limit works for that smaller class.

## Sufficiency

Use the same score with $\pi_t=\exp(-bt)$, $0<b<C$. It has a
geometric number of votes of mean $1/(1-\exp(-b))$. For each
positive exponent below C choose b strictly between the two.
The [variance identity](proof.md#accuracy) and the probability
bound $\Pr(D S_t\le0)\le\exp(-Ct)$ give a finite second moment
by the same geometric series.

## A requirement on every potential prefix

For truth $A=0$ take independent votes with probability e of yes.
For $A=1$ take probability $1-e$. Use subscripts 0,1 for these
two laws. Include the unused votes as a potential sequence.
For a fixed prefix w of length n, the expected final output
conditional on this potential prefix, over remaining votes and
**all** private coins, must be A under law A.

To prove this, use the requirement that the estimator be unbiased
for every permitted history-dependent response law. Vary the
probability of a yes at just one node of the response tree while
holding the rest of the tree at the chosen independent law. The
probability of reaching that *potential* prefix is positive and
unchanged. Even if the algorithm has already stopped, potential
answers can be generated without using the private coins. The
overall mean stays A for both choices of conditional probability.
It follows that the means conditional on the two child prefixes
are equal. Their common value equals the mean at the parent.
Induct from the empty prefix. Integrability at every finite
prefix follows from the second moment and positive probability.

Let $s(w)$ be the probability over the private coins that $T>n$
on word w. The contributions to the two conditional means on
$T\le n$ coincide, because both see exactly the same prefix.
Only the event $T>n$ can supply their difference of one.
Let $m_j(w)$ be the conditional second moment of Y given w
under law j. Cauchy–Schwarz gives

$$
 1\le\sqrt{s(w)}\left(\sqrt{m_0(w)}+\sqrt{m_1(w)}\right),\qquad
 2s(w)(m_0(w)+m_1(w))\ge1.
$$

This rules out zero survival on any word. It holds for arbitrary
private randomness and square-integrable outputs of either sign.

## Sum over ties

For even $n=2k$ take all words with k yes and k no. Their total
probability under either law is

$$
 h_n=\binom{2k}{k}[e(1-e)]^k
     =\exp(-Cn)\binom{2k}{k}4^{-k}.
$$

Each individual word also has equal probability under both laws.
Write $M=\mathbb E_0Y^2+\mathbb E_1Y^2$. If survival is common
to words of length n, summing the last inequality with these
probabilities yields

$$
 \Pr(T>n)\ge h_n/(2M).
$$

For unrestricted survival, instead sum the square root version
and use Cauchy–Schwarz again on the tie words. This gives
$\Pr_0(T>n)\ge h_n^2/(2M)$ and also the same lower bound under
law 1. This second proof of the adaptive limit requires validity
under all conditional laws. The [analytic argument](proof.md#why-faster-exponential-moments-cannot-work)
needs validity only for a continuum of independent coins.

For $k\ge1$, $\binom{2k}{k}4^{-k}\ge1/(2\sqrt{k})$.
It holds at one and the ratio of successive terms is
$(2k+1)/(2k+2)\ge\sqrt{k/(k+1)}$.
For any $\gamma>0$ the exponential moment equals

$$
 1+(\exp(\gamma)-1)\sum_{n\ge0}\exp(\gamma n)\Pr(T>n).
$$

The even terms alone make this infinite at C for the common
survival rule and at 2C for the unrestricted rule. This includes
equality, where a comparison of exponential rates alone would
not suffice.

The gain is in a tail exponent at finite variance. It does not
imply better precision per person-hour. The [finite comparisons](depth.txt)
illustrate the difference.
