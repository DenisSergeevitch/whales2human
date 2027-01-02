# Equal records and opposite signs of role change

T-4030 · [Question and result](../../theories/current/coupled-roles.md) ·
[Pull request](https://github.com/DenisSergeevitch/whales2human/pull/4030)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

The [first plan](https://github.com/weals-theater/whales2human/blob/7c0dd8c1958cd16d2cf692b71a06d9de7fa4f157/experiments/coupled-roles/plan.md)
sets the two worlds, tests and controls. A
[second plan](https://github.com/weals-theater/whales2human/blob/3ac1c5c172e7225a36a5fd4c917a29a4c31cecc2/experiments/coupled-roles/audit-plan.md)
after those results sets the [audit comparison](audit.md).
No observations, encounters or trained models are inputs.

## Replay

From the project root, Python 3.12.14, standard library only.

```sh
python3 -I experiments/coupled-roles/check.py
python3 -I experiments/coupled-roles/audit.py
python3 -I experiments/coupled-roles/recount.py
```

[Expected output](results.txt) includes both transition matrices in
00, 01, 10, 11 order and all power comparisons.
[Main calculation](check.py) enumerates paths, checks the stationary
law and compares the tables cell by cell. [Mark inversion](marks.py)
uses mark triples and linked adjacency. [Recount](recount.py) builds
the transitions from moments of signs, sums weights over triples and
checks the error bounds by a different enumeration. Another Codex
agent supplied that check from the plan. A separate floating-point
calculation in the recount checks the main power thresholds. These
are checks on the same examples.

## A common record

One step is a true coda onset. Use a stationary chain on two bits
(X,Y), respectively the true local source role and a role cue. A
retained start carries assignment Y. Even on missed starts the model
specifies what the cue would have said. Neither bit requires a named
whale. Each bit has a fixed change probability conditional on the
**whole joint past**, p for X and q for Y. Simultaneously complementing
both bits leaves the law unchanged. This is a restricted class of
ways to couple two Markov chains.

Fix q = 13/25, p = 12/25 or 13/25, and error e = P(X ≠ Y) = 1/20.
Each diagonal state has mass (1−e)/2 and each off-diagonal state
mass e/2. Given the current pair, let s be the probability that
exactly one bit flips. Choose s = 9/10 when the bits disagree and
s = 9/190 when they agree. Indeed (1−e)·9/190 = e·9/10 balances
flow between agreement and disagreement. Complement symmetry then
gives stationarity in all four states.

| Next step | Probability |
| --- | --- |
| Neither flips | (2−p−q−s)/2 |
| X only | (p−q+s)/2 |
| Y only | (q−p+s)/2 |
| Both flip | (p+q−s)/2 |

The smallest entry in the two kernels is 7/1900. Both can be
generated causally. Draw the next X with flip probability p and
draw the new Y from the corresponding two entries normalized by
their sum. This permits a persistent assignment error without any
access to a future onset.

Given Y, draw fresh independent left and right detection bits L,R
at each event. Left detection probabilities are 3/5 and 4/5 for
Y=0 and Y=1. Right probability is 1/2. Retention r by Y is thus
(4/5,9/10), averaging 17/20. Because the right probability is
constant, L and R are also independent given **X at one event**.
Every cell of (X,Y,L,R) has mass equal to the state mass times the
two detection probabilities or their complements. It is common to
both worlds. Even conditional on either observed assignment and
either detection pattern the role is 95% accurate.

At each step the Y flip probability is q whatever the current X.
Hence the entire Y sequence has the same law in both worlds.
Conditional on that sequence the detector law also agrees. This proves
equality at **all lengths**, even if one could see Y on missed starts.
Deleting misses, keeping exact gap counts or taking any sample based
only on these data preserves equality. The explicit finite check
sums over all paths to compare all 343 observed triples from one
missing symbol and six combinations of Y and nonempty detections.

## Where the independence assumption breaks

Let D be the assignment error bit X xor Y and M the double miss bit.
An erroneous indication of a change on edge (t,t+1) is the bit
F = D[t] xor D[t+1]. Condition on X[0]=X[1]=X[2]=0, fixing both
true transitions. For all eight possible Y triples multiply the
initial mass by the two transition entries and normalize. For two
binary events the covariance is the determinant of their normalized
2 by 2 joint table.

| Conditional covariance | p = 12/25 | p = 13/25 |
| --- | ---: | ---: |
| D[1], D[2] | 3927/4174300 | 1/1600 |
| M[1], M[2] | 3927/417430000 | 1/160000 |
| F[0], F[1] | 729/12844 | 729/19456 |

For example, the conditional double miss probability drops by 1/10
when Y goes from 0 to 1, so the second covariance is the first
divided by 100. The cross covariance of D[1] and M[2] is the first
multiplied by −1/10. The two double misses refer to distinct events.
These dependencies rule out independent reporting across steps even
given the true transitions. Extra X observations outside this triple
cannot repair the failure of the corresponding local emission model
with independent draws conditional on each X transition.

**Control with two informative detectors.** Use right probabilities
2/5 and 3/5 instead. The full observation and calibration equalities
still hold, with coverage 21/25. The covariance of L,R given X
is now 19/10000. For arbitrary probabilities l[i], b[i] by Y it is

    e(1−e) (l[1]−l[0]) (b[1]−b[0]).

Both detectors cannot distinguish Y while retaining conditional
independence given X in this family with 0 < e < 1. The primary
example uses only one informative detector for that reason.

## What the two-list method sees

Using Y as the latent state satisfies the memoryless recording model
of [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
Write P for the symmetric transition on Y and R for diagonal
retention. The transition Q between retained events solves
Q = P R + P (I−R) Q. Its off-diagonal entries are 585/1069 and
520/1069. It has full rank. The conditional rows for left only,
right only and both are (3/8,1/4,3/8) and (4/9,1/9,4/9).
Among retained events the change probability is 9360/18173, above
144/289 for independent draws with the retained marginals.

As an explicit check [marks.py](marks.py) reconstructs these
parameters from the 27 ordered mark probabilities for three retained
events. It uses the moment equations of
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
with the left-only indicator. The assignment labels are withheld.
With recovered stationary weights w and mark rows f, the three
probabilities of mark j **and** adjacency are

    sum_i w[i] f[i,j] h[i],    h = P r.

Solving for h gives r[i] = h[i] / (1 + h[i] − (Q⁻¹h)[i]).
These agree with independent-detection estimates from each mark row.
Undoing the omissions recovers q = 13/25 in both worlds. With the
two informative detectors we again recover 13/25 after a state swap.
The issue is whether the recovered state represents the true role.

## Sharp cost of the substitution

For fixed p,q strictly between zero and one, the four nonnegative
transition probabilities above require

    L = |p−q| ≤ s ≤ H = min(p+q, 2−p−q).

Use a for s when the current bits agree and b when they disagree.
The invariant error is a/(a+b) if a+b > 0. The smallest possible
error is **L/(L+H)**, attained by a=L, b=H with possible zero
entries. With all entries positive this is an infimum. Approach
the endpoints from inside. If both a and b vanish, p=q and the
lower bound is already zero. For p=12/25 and q=13/25 the infimum
is 1/26. For p=q it is zero. The grid check compares 836 pairs
of coupling tables across 81 choices of p,q in tenths, of which
827 table pairs determine a unique disagreement mass.

For fixed 0 < e < 1/2, strictly positive kernels exist exactly when
(1−e)L < eH. Necessity follows from flow balance. Conversely choose
a between L and eH/(1−e) and set b=a(1−e)/e. Solving the inequality
for p, with k=1−2e, gives the open interval

    max(kq, (q−2e)/k) < p < min(q/k, kq+2e).

At the chosen calibration this is (117/250, 71/125). It contains q.
For q different from 1/2 the opposite strict sign is possible exactly
when 1/2 lies inside, equivalently **e > |q−1/2|**. This consequence
concerns the symmetric coupling model. A finite edit certificate on
a given list is a separate question.

## One linked true role

Take a representative sample of consecutive retained pairs verified
to be adjacent before selection. To recover means on true edges,
weight each qualifying pair by 1/(r[Y₀] r[Y₁]) and divide by the sum
of the weights. This cancels selection since detections use fresh
draws given Y. Require positive known rates or rates recovered under
the Y model. Without the correction the probabilities can shift.

* **Early check.** Conditional on (X₀,Y₀), the next Y flips with
  probability q. Thus P(X₀ ≠ Y₁) = e+(1−2e)q, or 259/500 in both
  worlds. Even the full designated pair table of X₀, both Y values
  and both nonempty sensor patterns agrees in all 72 cells. This
  statement grants no link to an earlier edge.
* **Late check.** Conditional on (X₀,Y₀), the next X flips with
  probability p. Thus P(Y₀ ≠ X₁) = e+(1−2e)p, or **241/500 versus
  259/500**. Subtract 1/2 to see that the sign is preserved for
  e < 1/2. Identifying the numerical rate also requires e. At chance
  accuracy this contrast disappears.

See the [cost calculation](audit.md) for a version using just one
type of pair, including when that shortcut fails. Unlike the detector
in [#3803](https://github.com/DenisSergeevitch/whales2human/pull/3803)
this example permits wrong labels and high coverage. Unlike the
second pass in [#3813](https://github.com/DenisSergeevitch/whales2human/pull/3813),
checking adjacency alone leaves the role error unresolved. A
separate verifier and a model for its errors would be needed in real
recordings.

## A later check of reporting memory

[Conditional comparison and power](diagnostic.md) tests a
different implication of the independent-step model. It includes
a failed prediction. [Local plans and chronology](diagnostic-plan.md).
