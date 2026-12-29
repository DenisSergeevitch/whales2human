# A separate prediction for perfect joint labels

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Supplement to [the field plan](plan.md). This is written after preliminary
field bounds showed both signs at the first erasure, even at matched
per-piece totals. We already have a proposed algebraic construction.
This records its target before numerical checks. It changes no field
rule. The same questions of identifying a sign from observation laws
motivate [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
and [#4317](https://github.com/DenisSergeevitch/whales2human/pull/4317).

Fix a finite roster of true speakers with strictly positive stationary
frequencies known exactly. Each event receives an error-free fixed vector
of labels. Every reporter is present. Every event is observed in order.
These assumptions are deliberately stronger than those of the field
audit. Consider all strictly positive reversible Markov chains of
speakers with those frequencies.

I predict that the law of the joint label sequence universally determines
the sign of the individual switch excess exactly when that joint map is
injective. Check both the comparison with independent draws and expected
excess over shuffling at the counts realized in a fixed window of any
length at least three. In the latter, average over windows drawn from
the stationary chain. Never condition that expectation on a particular
realization of the totals.

For every map with a collision, seek two chains with identical observed
laws of all lengths and strictly opposite individual signs on both
scales at once. For nonconstant reports require positive excess under
every nonconstant grouping of the observed signatures in both chains.
The candidate assigns separate eigenvalues to variation between and
within signature groups. Check the constant case separately. One
counterexample to either implication or sign clause defeats the claim.

Use exact arithmetic on all set partitions of 2 to 5 states, including
unequal frequencies. Check positivity, detailed balance, observation
laws and signs, and test the finite-count expectation by direct short
word summation. Include a three-speaker example with a binary collision
and two binary reporters that jointly separate speakers. Count this as
a model result even if the construction succeeds. No field identities,
causal exchanges or behavior can be inferred from its verification.
