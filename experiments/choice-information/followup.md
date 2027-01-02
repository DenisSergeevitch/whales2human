# The value of a blind second reading

[Study](study.md) · [Analysis plan](plan.md) · [Finite checks](blind.py) ·
[Quarter-audit verifier](quarter.cpp) · [Statistical cross-check](check_audit.py)

This is an **independent-response design calculation**. It is conditional
on a response having occurred, with its form sometimes unreadable.
A missing start, an uncertain source or an unusable recording requires
a different model. The 90% visibility is hypothetical. A failed
second reading is outside the model.

## Selection laws and what the observer knows

In each independent trial the cue direction \(Z=+1\) or \(-1\) is
equally likely. Under the null the chance of a five is \(p\). Under
the alternative it is \(p+Zd\), with \(d=.05\). The main example is
\(p=.5\). Let \(X=1\) mean a match to the cue's favored form.
Then \(q=P(X=1)\) is .50 or .55. This reduction also works with
unknown common \(p\) when the directions are fair and the conditional
probabilities are admissible. A separate unconstrained baseline for
each direction could already absorb the effect.

Each direction has visible probability \(c=.90\). Let \(m=1-c\),
and \(h=P(X=1,\mathrm{hidden})\). The selection law can depend on
both cue and form and can differ by trial and between the competing
laws. Trials are independent. There is no feedback in this audit
example. Audit each hidden response independently with probability
\(a\), recovering the form correctly. The observed law in the order
visible match, visible mismatch, audited match, audited mismatch,
unrecovered is

\[
 P(q,h)=(q-h,1-m-q+h,ah,a(m-h),(1-a)m),\qquad 0\le h\le m.
\]

All these allocations are feasible in the example. At \(p=.5\)
assign hidden match mass \(h\) in each direction independently,
leaving the same conditional table for \(X\) given either direction.
Thus the difficult pairs below still work even when the test sees
\(Z\). The constructive tests need only the five categories.
We require one randomized test with size at most .05 for every
permitted null and power at least .80 for every permitted alternative.

### Keep the flag

If primary and recovered forms are combined without provenance,
the visible match mass is \(q-(1-a)h\). Its range under the two
laws overlaps exactly when \(d\le(1-a)m\). The other two probabilities
are determined by this mass since the total read fraction is fixed.
For \(a=.5\), choose \(h_0=0\) and \(h_1=.10\).

| Law | Visible + | Visible − | Audited + | Audited − | Unread |
|---|---:|---:|---:|---:|---:|
| Null | .50 | .40 | 0 | .05 | .05 |
| Alternative | .45 | .45 | .05 | 0 | .05 |

Each pooled law is (.50, .45, .05). No number of independent trials
can separate them. For this **known pair** with the flag, rejecting
on at least one audited match has size zero and power
\(1-.95^{100}\approx .9941\) at 100 responses. Other permitted nulls
can yield audited matches. The 678 threshold concerns one test meeting
both error targets uniformly over the class.

With the flag and \(a>0\), the population value
\(q=P(V+)+P(A+)/a\) is identified. For no audit the sharp boundary
is \(d\le m\). At or below it, the worst-case power of the best
size-.05 test is .05 at every count. A coin toss attains that power.

These impossibility statements allow **competing** selection
mechanisms. If a single unchanged pair of per-label reading
probabilities must give exactly \(c\) under two distinct response
laws within a direction, subtracting the two visibility equations
forces both probabilities to equal \(c\). This is a stronger
assumption than matching observed coverage.
[Visibility.lean](Visibility.lean) checks both results.

## Necessary counts by weighted overlap

For a single difficult pair of laws and any price \(\lambda>0\),
test power at size .05 is at most

\[
 1+\lambda/20-\sum_\omega\min(P_1^n(\omega),\lambda P_0^n(\omega)).
\]

This follows by bounding each rejection probability between zero and
one. Deleting positive summands from the overlap gives a safe upper
bound. The following are explicit witnesses. No optimality of the
chosen pairs is required.

| Audit | n | Numerators under the null | Under the alternative | Denominator | Price | Power at most |
|---|---:|---|---|---:|---:|---:|
| 1/2 | 677 | 906,894,47,53,100 | 988,812,56,44,100 | 2,000 | 11/4 | .7996311423 |
| 1/4 | 800 | 1824,1776,44,56,300 | 1964,1636,59,41,300 | 4,000 | 68/25 | .7998454293 |

[blind.py](blind.py) sums exact integer mass across the number
initially hidden, the number audited, and the audited matches.
For those counts the likelihood ratio increases with the number
of initially visible matches. An integer binary search finds the
crossing and two cumulative tables supply the overlap. For the half
audit include 39–101 initially hidden and 9–64 audited. For the
quarter audit use 39–119 and 3–49. The mass omitted is charged against
the claim. A separate conditional-binomial calculation checks the
limits, including the small mass outside the integer calculation.

## Sufficient counts by explicit tests

For a fixed test its rejection probability is affine in each \(h_i\)
separately. Independent mixtures of endpoint laws reproduce the joint
law. Thus each extremum occurs at a vertex of the box. These tests
are symmetric in the trials, so only the number of high endpoints
matters. There are \(n+1\) possibilities per hypothesis, including
both uniform endpoints. The law need not be the same across trials.

### Audit one half

For **678** known responses use scores \((1,-1,2,-2,0)\). Reject
when their sum exceeds 45. At equality use probability

\[
 \operatorname{clip}_{[0,1]}
 \bigl(1.077864-.015275J_+-.014245J_-\bigr)
\]

where \(J_+,J_-\) count audited matches and mismatches. The
ZCHOICE1 calculation in OpenResearch supplied this rule and the
677 pair. Our separate [integer convolution](blind.py) forms
the powers of the two extreme one-response distributions by
multiplication and evaluates each split. To compute a tie weighted
by the number of audited marks of one kind, remove one such position,
score the rest at the shifted threshold and multiply by its mass
and the number of positions of that kind. Bound the effect of clipping
by its maximum at each total number audited, which has binomial law
with parameters 678 and 1/20. Across all 679 splits per hypothesis,
size is at most .0499993074 and power at least .8000018514.

### Audit one quarter

For **801** known responses sum the integer scores
\((138,-138,543,-560,7)\). Add an independent uniform integer
from −40 through +40 inclusive, and reject at **7,573 or above**.
Keep unrecovered responses in the sum. The weights, cutoff and
jitter were found after exploratory searches over these synthetic
laws. The check covers all allowed endpoint counts after search.
For example, simpler proportional weights did not give sufficient
uniform power at this count. A smoothed characteristic-function
calculation suggested perturbing the signed inverse-probability
weights and using the mask count. Only the resulting integer
certificate determines the conclusion.

[quarter.cpp](quarter.cpp) keeps subprobabilities for sums from
−55,000 to 55,000. At scale \(2^{52}\) each update rounds down.
Multiplying by a nonnegative probability kernel and discarding paths
outside that range preserves the lower bound. A row retains at most
unit mass. Combining the two partial laws gives a direct lower bound
on rejection. For an upper bound add the full missing mass of the
product. The calculation averages over the 81 jitter values with
integer arithmetic. Kernel numerators sum to 40. Each row update
fits in 64 bits and each final scaled sum in unsigned 128 bits.
All 802 splits per hypothesis give size at most .0499866142 and
power at least .8000696318. The largest probability allowance for
discarded mass is at most \(35\cdot10^{-10}\).

The two upper limits below 80% at the preceding counts, the two
feasible tests and monotonicity prove the two minima. At complete
recovery, simply use every label. The balanced pair with response-
independent reading supplies the matching impossibility at 616.
The distinct result **614** in [bounds.md](bounds.md) lets the
observer choose the most favorable conditional risks as well.

### Independent numerical check and limits

[check_audit.py](check_audit.py) uses a roots-of-unity sum over the
distribution of the integer statistic and its boundary terms. Its
powers of two exceed twice the largest possible absolute sum. It
checks every split independently of the coefficient calculation.
This floating-point route checks for discrepancies, while the integer
arithmetic supplies the inequalities. The analytic reduction to
endpoints and the weighted overlap inequality are checked in Lean.
The large numerical convolutions are outside Lean.

The result assumes randomized sampling with known inclusion probability
among **all** missing forms. Taking a fixed quota or the easiest cases,
changing eligibility in hindsight, missing the existence of returns,
shared errors, attrition on the second reading or duplicate recordings
can invalidate these counts. A counterexample shows why dependence
matters. If every match bit copies one latent Bernoulli bit, even
complete recovery yields at most .055 power at size .05 in the .50
versus .55 comparison. This claim follows from a maximum likelihood
ratio of 1.1. The number of rows alone cannot diagnose that problem.
