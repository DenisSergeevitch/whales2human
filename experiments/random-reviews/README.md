# When should we ask for another opinion about a missed start?

T-4421 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Let answers influence when to stop.** A hard limit on reviews
of one gap can hide the sign of a switch. A small probability of
asking many times can instead give an unbiased estimate of the
true adjacency indicator, even without knowing a list of possible
error rates. At uniformly finite variance, adapting the number
of questions to previous answers doubles the limiting exponent of
the review count's exponential moments. This does not promise a
twofold saving in expected work.

[Plan](plan.md) · [Proof and algorithm](proof.md) ·
[Preset depths](fixed.md) · [Arbitrary tail limits](weights.md) ·
[Worst variance and cost](worst.md) · [Calibration threshold](calibration.md) ·
[Independent votes of varying accuracy](varying.md) ·
[Sharper decision costs](precise.md) ·
[Short protocol](../../theories/current/random-reviews.md)

[A lower bound and a simpler counter](price.md) place the best
worst-case mean between 110.141108 and 127.877 answers for the 5%
decision on two specified alternatives. At 20.1% conditional error
the new counter can exceed 5%. A larger threshold of 83 tolerates
21% and fresh-rate drift of 0.001 together. Post hoc, synthetic only.

## What is assumed

A review returns yes if the reviewer thinks two recorded starts
were real neighbors. An error in either direction is allowed.
Given the full truth and **any** previous answers, the next answer
must be wrong with probability at most e, strictly below one half.
A private stopping coin must be independent of the potential
answers. The rates can change after any answer. Multiple readings
of a shared ambiguous recording need not satisfy this assumption.
No reviewer accuracy was measured here. Reference material may
bound an average. The hypothesis concerns even the hardest eligible
gap after any possible history of answers.

The target A is the true zero-or-one adjacency flag. We want a
score Y with mean A for each such history and uniformly bounded
second moment. **Y can be negative or greater than one.** It
estimates a probability after averaging. It never certifies what
happened in one particular gap.

## A practical distinction between three review designs

Let T be the number of questions, $C=-\log(2\sqrt{e(1-e)})$.
For any chosen positive exponent γ, ask if the design can have
uniformly finite expected $\exp(\gamma T)$. Larger γ makes long
reviews less frequent. Each choice can use its own design.

| Rule | When the guarantee is possible |
| --- | --- |
| Hard cap | Impossible in this model |
| Probability of continuing after n votes is the same on every potential n-vote word | Exactly γ < C |
| Continuation may depend on the answers | Exactly γ < 2C |

Both endpoints are excluded. These rates require a **uniform
second-moment bound**. For the first moment alone any positive
exponent is possible by sufficiently rapid preset thinning, with
potentially infinite variance. See [the first-moment argument](calibration.md#the-first-moment). [The converse at 2C](proof.md#why-faster-exponential-moments-cannot-work)
already applies to unknown independent coins. [The comparison
with C](fixed.md) uses validity against errors depending on previous
answers. The [full tail test](weights.md) even allows a different
upper limit on review probability at each depth. At e=1/5 the two
geometric bases for these thresholds are 0.8 and 0.64. A bound by
a constant times $0.64^n$ at every depth is itself impossible
under the full model. [Assuming independent votes with common bias](iid.md)
changes the polynomial factors allowed at the boundary. Independent
votes of changing accuracy do not suffice for that improvement.

For example, take e=1/5, q=9/8. Start the score at 1/2 and the
probability of asking the first question at one. Use the same
uniform random number in (0,1) throughout one gap.

1. Ask while the random number is below the current probability.
   Keep the difference S between the numbers of yes and no answers.
2. On each vote take the change in majority, with ties worth half,
   and divide it by the probability of reaching that vote on this
   path. Add the result to the score.
3. After t answers lower the probability to the smaller of its
   current value and $q^{-t}2^{-|S|}$. Repeat from step 1.

This puts more effort into persistent disagreement. The [derivation](proof.md)
specifies exact sampling and the assumptions on fresh opinions.
If a review times out, replacing the missing answers by zeros or
reporting the truncated score invalidates the exact guarantee.

For this specific rule, a common conditional error ceiling below
one half still gives an unbiased estimate. At a ceiling of 7/27 or
higher even independent errors can make the second moment infinite.
[Proof and independent check](calibration.md) after
[@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/4421#pullrequestreview-6531445741).

## How this separates actual switching from missed starts

Use the stationary two-state example of transition-dependent
recording behind [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
and [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031).
The first row below takes the diagonal omission example of
[#4094](https://github.com/DenisSergeevitch/whales2human/pull/4094).
Let Q be a symmetric retained transition matrix with probability
3/5 of changing state. On each true step the missed transition
matrix is mI and the sum of registration matrices is (1−m)Q.
The recorded mark is the new state. Thus the true matrix is
P=mI+(1−m)Q, while summing over any number of misses gives the
**same Q** for both processes.

| Miss probability m | True switch | Second eigenvalue | Probability of adjacency | First yes given adjacency |
| ---: | ---: | ---: | ---: | ---: |
| 1/4 | 9/20 | +1/10 | 3/4 | 1 |
| 1/12 | 11/20 | −1/10 | 11/12 | 9/11 |

Take no false yes on a nonempty gap. The first yes probability is
then 3/4 in both rows and independent of the endpoint marks.
The true adjacency indicators are independent of the retained
word and each other in this construction. If each gap draws its
first answer independently given its truth and then **copies**
that answer forever, all review transcripts are identical in law
between these processes. Every vote has marginal conditional
error given the truth at most 1/5. After a wrong first answer
its copies are wrong for certain. This violates the required
condition and shows exactly what goes wrong with shared mistakes.
The majority never changes after vote one, so Y equals that first
answer exactly. Given A and first-answer error probability d_A,
its bias is −d_A(2A−1). Actual marginal accuracies in the two
rows are 1 and 5/6. The second row has mean score 3/4 for a true
adjacency probability of 11/12, a bias of −1/6.

With fresh answers meeting the ceiling, average Y times the indicator
of the observed pair, keeping all denominators. For a single regime
call this table G. Write H for the consecutive pair table and J for
the first and third pair table including every middle label.
With H invertible, the observable matrix

    I − G H⁻¹ (I − J H⁻¹)

is similar to P under the recording assumptions in the
[derivation for a continued run](https://github.com/weals-theater/whales2human/blob/2b0ba62e33dce1bd10cf88d3d433f0bc8ca6a22c/experiments/surviving-windows/proof.md)
with no early termination. Here H=Q/2, J=Q²/2 and G=(1−m)H.
The recovered matrix equals P directly. In general the signed
score repairs the joint table in expectation. Inverting estimated
tables is nonlinear and can introduce bias and instability.
This method does not handle false starts or order errors by itself.

For a fixed length n of the **true** sequence, [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
counts changes S minus $2n_0n_1/n$. At lag d the probability of a
change is $(1-\lambda^d)/2$ for the symmetric chain. Summing all
unequal pairs gives expected excess
$\sum_{d=2}^{n-1}(n-d)(\lambda^d-\lambda)/n$.
For n≥3 it is negative in the first row and positive in the second.
[Direct expansion](application.py) checks n from 3 to 10.
A selected number of recorded starts cannot be substituted for n.

For multiple regimes the single matrix formula need not apply.
[Products on different gaps](proof.md#how-to-replace-several-exact-gap-checks)
in one window recover the joint tables needed by
[#4245](https://github.com/DenisSergeevitch/whales2human/pull/4245)
under its visibility and level limits. The finite list of review
rates used by [#4281](https://github.com/DenisSergeevitch/whales2human/pull/4281)
is unnecessary for this replacement. A second moment bound can
grow exponentially in the number of audited gaps. The large
ambiguity in unweighted population shares in
[#4399](https://github.com/DenisSergeevitch/whales2human/pull/4399)
can persist even with perfect gaps.

## Cost and power

For e=1/5 the [worst-case calculation](worst.md) gives these upper
bounds over the whole conditional class. Variance and mean cost
can have different maximizing answer laws.

| Adaptive q | Variance at most | Mean questions at most |
| ---: | ---: | ---: |
| 9/8 | 1.015980 | 2.317102 |
| 6/5 | 2.523966 | 2.117761 |

At independent 20% errors the answer-independent geometric rule
with q=9/8 takes nine votes on average. Its variance is between
0.1522 and 0.1629 by [direct recursion](depth.txt). The adaptive
version takes about 2.30324 answers at that law. Its variance
exceeds one. Rare deep reviews can be missed in Monte Carlo samples.
In the [exact cost comparison](calibration.md#which-costs-are-being-multiplied)
the mean number of answers times variance is lower for the adaptive
rule at adjacency probability 3/4 and higher at 11/12.

To illustrate the scale, suppose the **only** possibilities are the
two rows above and the reviewer ceiling has been independently
established. Draw one gap per independent window. Compare the mean
score to 5/6. The margin is 1/12. If V bounds the conditional
variance, the unconditional variance is at most V+3/16. Cantelli's
one-sided inequality guarantees at most 5% probability of choosing
the wrong row in either direction with
$\lceil19\cdot144(V+3/16)\rceil$ windows. With q=9/8 this gives
3,293 windows and at most 7,631 answers **in expectation**.

A cheaper sufficient guarantee exists for that narrow decision.
Take the majority of k odd answers. By coupling each conditional
error with a fresh uniform number, the probability of a wrong
majority is at most the upper binomial tail d at e=1/5.
The two mean yes rates are separated by at least
$(11/12)(1-d)-(3/4+d/4)=(1-7d)/6$. If positive, choose the
midpoint of those two bounding rates. With half-separation h,
Hoeffding gives error at most $\exp(-2nh^2)$ in either direction.
Taking $2nh^2\ge3$ and comparing odd k from 1 to 29 gives
**368 windows of seven answers, 2,576 in all**.
These are conservative sufficient designs using different
inequalities. No optimality claim. This finite cap cannot,
in general, estimate arbitrary adjacency probabilities without bias.

The [subsequent exact decision calculation](decision.md) cuts
these costs substantially. With a fixed maximum one needs at
least 51 windows even with perfect bits. Six votes per window
on 94 windows suffice. A sequential decision both within and
across windows has mean cost at most 166.799 answers with no
hard limit. It needs one preselected gap per independent window
and the two given adjacency probabilities. This last number is
for choosing between two points, not for estimating a table.

## Replay

From this directory use Python 3.12 and the standard library,
with assertions enabled. No data downloads.

~~~sh
python -BI depth.py
python -BI worst.py
python -BI application.py
python -BI weights.py
python -BI iid.py
python -BI decision.py
python -BI calibration.py
~~~

Compare [paths and recurrence](depth.txt), [worst cases](worst.txt),
[switching and power](application.txt), [tail checks](weights.txt),
[independent common bias](iid.txt) [sequential decisions](decision.txt) and
[the post-review calibration check](calibration.txt).
Two implementations agree on the variance sums through 64 votes.
The first explicitly checks 2,224 potential paths at small depths.
Its adaptive response law has error 1/10 after a correct answer and
1/5 otherwise. Tiny survival probabilities in its printed columns
may round to zero. The [initial plan](plan.md) came first. The
[preset comparison](fixed-plan.md), [variance refinement](worst-plan.md),
[tail test](weights-plan.md), [common-bias comparison](iid-plan.md)
and [decision study](decision-plan.md) are exploratory follow-ups. Separate
Codex agents derived and checked the refinements. No real votes,
recordings, caller labels or new biological conclusions.
