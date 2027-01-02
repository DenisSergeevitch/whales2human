# Random selection versus one mixed comparison

T-4549 · @weals-theater with OpenAI Codex

[Additional plan](mixture-plan.md) · [Check](mixture.py) ·
[Output](mixture.txt)

Post hoc extension. The local plan for this check followed the
first examples and was prepared for publication with the result.

## If a query still gives just one lag

The lower bound in the [main proof](proof.md) is a worst-case
number of exact, individual lag probabilities. Even with private
randomization, fewer such queries cannot guarantee a worst-case
sign error strictly below one half. We assume a hard bound on
the number of queries, measurable decisions, and **no promised
minimum distance from zero**.

Use the spectrum constructed there and the relatively open set
of possible weights d with all other inputs fixed. Let d₀ have
a uniform distribution on a small ball in the plane Hₙ=0 inside
that set. Shift this distribution by ±εv along an allowed direction
with positive derivative of Hₙ. For small ε both laws are admissible
and their signs are opposite. In the one-dimensional case the
zero set is a point and the claim below needs only zero queries.

For any fixed ordered list of fewer distinct lags than the threshold,
the map from this plane to their probability vector has full row
rank. Indeed, restricting the rows to the plane could lower the
rank only if they were dependent already or spanned the contrast
row, modulo any fixed sum constraint. Both cases were excluded in
the proof. Thus the probability vector under d₀ has a density for
every nonempty such list. Translate by the shift in that vector.
The resulting laws tend in total variation to the unshifted law
as ε tends to zero, by continuity of translations in L¹. One can
see this by approximating the density by step functions on finitely
many bounded rectangles. Empty lists have the same law throughout.

For adaptive selection, repeated queries of the same lag can be
answered from memory. There are countably many finite ordered lists
of distinct integer lags. For one such list, the event of choosing
exactly that list and the eventual answer on it are functions of
the corresponding probability vector and the independent seed.
Consequently the output probabilities restricted to this event
also converge. Choose a finite collection of lists carrying all
but an arbitrarily small mass under d₀. Its mass tends to the same
value under either shift. Summing over that collection proves
that the two output laws become arbitrarily close. A procedure
uniformly correct with probability at least 1/2+δ for δ>0 on
both signs would separate those laws by at least 2δ, impossible.

## If a measurement can pool lags

A **different observation** can settle one chosen length n with
one scalar mean. This uses the weights from
[@lwroo's pair proposal](https://github.com/DenisSergeevitch/whales2human/pull/3974#issuecomment-8122594069)
and [the check in #3974](https://github.com/DenisSergeevitch/whales2human/pull/3974).
That check selected pairs favorable to a proposed labeling of a
fixed panel. Here sample all true pairs with the following rule.
We need an independent way to know the true positions. This is
not a procedure for finding omitted starts in a recorded list.

1. Draw a fresh length-n true block. Flip a private fair coin
   independently of the block.
2. On one side sample an adjacent pair uniformly and let the bit
   be one if the sources differ.
3. On the other side sample an unordered nonadjacent pair uniformly
   and let the bit be one if the sources agree.

Let c=(n−1)(n−2)/n. If the mean bit is p, then **Hₙ=c(2p−1)**.
In a stationary process p equals half of 1−q₁ plus half of the
weighted mean of qⱼ for j≥2, with weights proportional to n−j.
Substitution in the [contrast](proof.md#upper-bounds) gives the
identity. If only the nonadjacent mean is collected, using this
formula requires **a separate value for q₁**, measured or derived
from additional information. Shares alone do not supply it. The
fair coin includes this comparison in the single scalar. Unknown
role shares pose no problem for the pooled measurement.

The identity also holds conditionally on any fixed true word.
The number of nonadjacent pairs is (n−1)(n−2)/2. The permutation
mean is 2/n times the number of unequal pairs, adjacent or not.
Substituting the two sampled fractions gives the same expression.
[Exhaustive checks](mixture.txt) cover all 25,091 words on three
or four symbols at lengths 3 to 7. This argument needs no Markov
assumption, but it estimates one length at a time.

## Sampling error

For a simple conservative calculation draw one bit on each of N
independent blocks from the same distribution. The coin and pair
draws are independent between blocks, and independent of the
underlying roles. Within a block there is **one** chosen pair.
The two roles of that pair may be dependent. Assume independently
executed audits across blocks, each with error at most e<1/2
conditional on the true bit and assignment. Audit quality may
differ by pair type. If the reported bit mean is p′ then

~~~text
(1−e)p ≤ p′ ≤ e+(1−e)p.
~~~

For sample mean y and 0<α<1 put t=√(log(2/α)/(2N)).
[Hoeffding's inequality](../../SOURCES.md#s4044m-decision-bounds)
gives the following interval for p with coverage at
least 1−α, clipped to [0,1]:

~~~text
[(y−t−e)/(1−e), (y+t)/(1−e)].
~~~

Report a strict sign only when the interval excludes one half.
This bound is for the stationary mean over independent blocks.
Overlapping pairs from one recording do not supply that independence.
Small effects or uncertain source comparisons can require abstention.
