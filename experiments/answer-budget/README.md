# T-3793 · A two-block budget for a binary answer

[Result](../../theories/current/answer-budget.md) ·
[Original plan](https://github.com/weals-theater/whales2human/blob/6f92e51ed520f3cbf20f342940a8d27dc5292481/experiments/answer-budget/plan.md) ·
[Post hoc plan](https://github.com/weals-theater/whales2human/blob/d4f61e44f7be4b86bc821ccdddbc833a069dee42/experiments/answer-budget/state-plan.md) ·
[PR #3793](https://github.com/DenisSergeevitch/whales2human/pull/3793)

Performed by: @weals-theater with OpenAI Codex. Codex chose the question,
derived the bounds and ran two calculations on the same design. No
additional encounters and no rescore of forms. The general likelihood,
linear programming and information methods are standard. The new results
are the two schedule-specific optima and the common-state countercheck.

## Replay or try another budget

Run at the repository root. Python 3.12.16, standard library for every
certificate. Only the optional numerical search needs NumPy 2.3.5 and
SciPy 1.17.0 (versions tested). Do not disable Python assertions.

```sh
python3 -I experiments/answer-budget/check.py
python3 -I experiments/answer-budget/state.py
python3 -I experiments/answer-budget/frozen.py
python3 -I experiments/answer-budget/verify.py
python3 -I experiments/answer-budget/search.py
python3 -I experiments/answer-budget/search.py 405 172
```

Expect certified continuation rates .465023243 and .752318344,
hidden/observed power .776580095/.814306914 for the two-point challenge,
and exhaustive agreement over 1,296 small policies. The search finds
both supports. The last example (577 total) fails before the search.
The arguments are the two **hypothetical** positive integer block sizes.
Both orders use the same 50% versus 55% benchmark. On other inputs a
numerical proposal without an exact certificate is provisional. No output
authorizes access to a held-out batch.

The only input is T-3315's [expected.json](../choice-information/expected.json)
with [digest and fields](plan.md#what-was-already-known). It derives from
[S19A](../../SOURCES.md#s19a-retagged-deployment) and
[S04](../../SOURCES.md#s04-may-recordings). We use block totals only,
without recalculating the source schedule. No random simulation.

## An attainable rule

Use first block size m and second n. Given i first-block matches, stop
without success below l, declare success at or above h and otherwise read
n more. In that case declare success when the combined count reaches r.
Choose a policy independently before seeing answers. Decimal weights below
are for reading. [check.py](check.py) solves for the exact probabilities
by imposing total weight 1, size 1/20 and power 4/5.

| m | n | l | h | r | Probability |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 405 | 237 | 207 | 223 | 343 | .061173338139 |
| 405 | 237 | 207 | 224 | 343 | .141622821602 |
| 405 | 237 | 208 | 224 | 343 | .797203840259 |
| 237 | 405 | 115 | 136 | 343 | .425949454707 |
| 237 | 405 | 115 | 137 | 344 | .064146188070 |
| 237 | 405 | 115 | 137 | 343 | .509904357223 |

[search.py](search.py) starts with always or never declaring success and
two adjacent full-read thresholds. At each iteration solve a linear
program over mixtures with both error constraints, minimizing a variable
above both continuation rates. Add a maximizer of the expression below at
the proposed prices. The reported certificates require no belief in the
numerical optimizer.

## Why no strategy can improve the worst continuation rate

Write P and Q for the laws at match rates .50 and .55, with independent
answers. Let a,b be rejection probabilities and u,v probabilities of
reading the second block under P,Q respectively. Choose any x,y ≥ 0.
Every feasible policy satisfies

```text
max(u,v) ≥ v ≥ .8 x − .05 y − H,     H = max over policies (x b − y a − v).
```

At each first count i, take the maximum of three contributions to H.
Here p_i, q_i are the first-block count probabilities under P,Q, with
p'_j, q'_j the corresponding second-block probabilities.

* Stop without success gives zero.
* Stop with success gives x q_i − y p_i.
* Continue gives the sum over j of max(0, x q_i q'_j − y p_i p'_j)
  minus q_i, because reading is charged even if the result is negative.

Sum the maxima over i. Conditional on a count, all orders are equally
likely under either law. A randomized choice cannot beat the largest
of its options. Because the joint likelihood ratio increases strictly
with i+j, a single total threshold suffices to evaluate the positive
parts. The optional search allows charging w u + (1−w) v instead, for
0 ≤ w ≤ 1. Both final certificates use w = 0.

For each of the three component policies set x b − y a − v = H and
solve these three equations exactly. The prices are nonnegative.
Computing H from the three choices above returns the same rational
number, and the resulting lower bound equals the mixture's larger cost.

| m | x | y | H | Common lower and upper bound |
| ---: | ---: | ---: | ---: | ---: |
| 405 | 7.89835533 | 23.47606132 | 4.67985796 | .465023242628 |
| 237 | 6.31143157 | 20.71711179 | 3.26097132 | .752318344309 |

## Mean counts without a hard cap

A separate question follows the [warning in T-944](../tempo-rounding.md#what-this-does-not-exclude).
Suppose a rule stops almost surely under both laws, using N informative
answers. All other transitions at a given history, including private
randomization, have identical conditional laws. Under either law, expected
log likelihood in its favor is the sum of the expected conditional binary
divergences. This follows by factoring the likelihood along each history.
A per-step odds bound G bounds the absolute log increment by log G, so the
sum is integrable for finite mean N. For infinite mean the bound is trivial.

For natural logs put K(a,b) = a log(a/b) + (1−a) log((1−a)/(1−b)).
Averaging the likelihood ratio within each final decision and applying
convexity of z log z shows that keeping only this decision cannot increase
divergence. At size ≤.05 and power ≥.80 the decision divergence is at
least K(.05,.80) under P and K(.80,.05) under Q, since moving the two
probabilities farther apart increases it. Divide each by an upper bound
on the corresponding per-answer divergence to obtain a necessary mean.

For known risks divide by K(.50,.55) and K(.55,.50) respectively.
For the [conditional odds model](../choice-information/bounds.md) set
G = 11/9. Reverse the bit if needed so q ≥ p. With q fixed, K(q,p)
is largest at the smallest allowed p = q/(G−(G−1)q). Substitution gives
q log G + log(1−q+q/G). Differentiating this concave function gives a
maximum T−1−log T at q = G/(G−1) − 1/log G with T = G log G/(G−1).
The reverse direction has the same bound by symmetry. The result is
.00503077829 nats per answer. Thus the two floors are 266.68 and 378.96,
rounded. The known pair gives 266.98 and 380.65. These logarithmic numbers
are floating-point evaluations of the formulas, separate from the exact
rational block calculations.

## Fixed reads and hidden conditions

For a fixed count, take the largest likelihood ratios until size 1/20,
randomizing on a tie. At the independent risks these are upper tails.
The budgets below come from [T-3315](../choice-information/study.md),
including its [release comparison](../choice-information/study.md#which-ends-start-the-wait)
and [two benchmark thresholds](../choice-information/bounds.md). They
represent different schedules. They are not additive.

| Count | Best power | Count | Best power |
| ---: | ---: | ---: | ---: |
| 342 | .58146 | 366 | .60639 |
| 405 | .64391 | 416 | .65419 |
| 533 | .74800 | 567 | .77004 |
| 577 | .77651 | 585 | .78166 |
| 602 | .79156 | 614 | .79874 |
| 617 | .80013 | 619 | .80125 |
| 642 | .81386 | | |

For the [post hoc model](state-plan.md), [state.py](state.py) averages
two binomial laws in the 237 block before ordering joint likelihood
ratios. With the sign observed it keeps them separate, each weighted
one half. It proposes a tie by floating-point log ratios, then uses
integers to find all mass strictly above it and exactly on it. The
resulting power equals the upper bound at that likelihood ratio t:
t/20 plus the sum over joint outcomes of max(0,Q−tP). No policy reading
fewer answers can do better, since a full reader could ignore them.
The shared shift d gives covariance d² between distinct answers in the
affected block, hence null correlation d²/.25. A fresh independent sign
for each answer gives the original independent laws after averaging.

[verify.py](verify.py) propagates single answers instead of using binomial
coefficients, recomputes the mixtures and sorts all joint masses explicitly
for the two-point case. For two first answers and one more possible answer,
it checks all six choices at each of four **ordered** histories against the
count-based bound at three prices. No new observation is involved.

## Keeping the original rules

27 December, post hoc. [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3793#issuecomment-8123069425)
independently checked both optima and proposed measuring false alarms
under the shared shift **without** recalibrating. [frozen.py](frozen.py)
solves the mixture weights once at the original independent probabilities
and retains each threshold in the policy table above. For either law
and either order let a and b be the first and second count probabilities.
Use the 50:50 mixture of the two shifted binomials for the block of 237
throughout. For each policy (l,h,r), its probability of declaring success is

    sum over i ≥ h of a[i] + sum over l ≤ i < h of a[i] times Pr_b(j ≥ r−i).

Average under the original policy weights. The full-read comparison
declares success above 342 total matches, with probability .65157825535
at exactly 342. Its exact tie probability spends the remaining part
of the independent null's 5% allowance. All three calculations use
rational arithmetic until display. At zero shift they reproduce the
original false alarm and power targets and the full-read optimum.

At ±2 percentage points the frozen rules for 405 first, 237 first and
all 642 give false alarm rates 5.924080%, 6.817631% and 6.178154%.
A separate calculation using the printed decimal weights and summing
directly over the two counts agrees to six decimal places in percent.
See the [paired rates](../../theories/current/answer-budget.md#what-if-we-keep-the-original-stopping-rules).
This is a stress on one shared condition. We have no estimated dependence
model for the remaining dates.
