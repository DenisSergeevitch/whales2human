# Who found something between two recorded calls?

T-4444 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Three searches with different unknown sensitivities can recover the
direction of true switching under the conditions below. Two can give
identical observations forever at opposite directions.** This concerns
population probabilities in a model. It does not show that three
listeners or three recorders in the field meet the conditions.

[Initial plan](plan.md) · [Derivation and examples](proof.md) · [Audit design](../../theories/current/gap-triad.md)

## A measurement to add

Between consecutive primary marks ask each extra channel one question.
Did it find any missed start in the gap? Keep the three separate bits
beside both marks. Do not require the channels to find the same start.
Do not collapse them to a majority. Also count marks two recorded steps
apart. Three new searches are in addition to the primary list.

The [ordering question](https://github.com/DenisSergeevitch/whales2human/pull/3974)
allows a comparison with permutations of a fixed set of marks.
[Testing adjacency](https://github.com/DenisSergeevitch/whales2human/pull/4005)
can separate misses from changes in the underlying source.
[Registration error](https://github.com/DenisSergeevitch/whales2human/pull/4031)
can alter the apparent roles as well. In [#4094](https://github.com/DenisSergeevitch/whales2human/pull/4094)
one channel detects misses at a common rate. Here none has to do so.
Unlike a [repeated review](https://github.com/DenisSergeevitch/whales2human/pull/4421)
there is no requirement that an individual answer be more likely
correct than wrong. The price is a different set of assumptions.

* Two hidden roles, positive stationary Markov transitions and one
  stable mechanism. Each step is missed or reported once with a binary
  mark. Roles may be mislabeled, order must be correct.
* Each extra search detects any given miss with a probability depending
  on the search and both roles on that transition. All probabilities
  are interior. No false finds. Given the path and the primary outcomes,
  searches are independent across channels and across missed steps.
  This condition is stronger than using different devices.
* No inserted marks, stopping, selective review or mixing different
  regimes. Use stationary retained reports. These assumptions require
  separate validation. The algebra cannot test them all.

## Decision and checks

Use probabilities, each table in row order 00, 01, 10, 11. G counts
adjacent retained marks, J counts marks two retained steps apart.
For every nonempty subset of searches use a copy of G counting only
gaps with no find by any search in the subset. Keep the denominator
unchanged. These are seven tables, indexed by masks 1 through 7.

1. Require nonsingular tables G and the seven copies. Form the five
   polynomial rows in the [proof](proof.md). Abstain unless rank five.
2. Solve nine linear equations. The determinant of the reconstructed
   transition is the second eigenvalue of the true transition. A
   negative value means *more* expected changes than random order,
   positive means fewer, zero means equal. The target is a fixed
   stationary block of true steps of length at least three.
3. This is a population calculation. Do not report the sign from a
   fitted rank or a small nonzero estimate alone. Slight table errors
   can be magnified by inversion. There is no finite-sample confidence
   guarantee here.

| Exact test | Outcome |
|---|---|
| First three-channel point in the plan | Rank 5. True and recovered eigenvalue −3/20. |
| Three constant searches of sensitivity 1/2 | Rank 0. No decision by this rule. |
| Two-channel construction | Same complete retained law at −3/1000 and +13/4000. |
| Post hoc perturbation of one repeated sensitivity | Same operators again, opposite signs. The proof gives an open set. |

Both initial predictions survived. A rational witness suffices for
the rank claim because the failure set is algebraic. The proof of
an open set was added after the two-channel example. This does not
mean all two-channel data are ambiguous.

## Reproduce

From this directory run `python3 -I check.py` with assertions enabled,
Python 3.11 or later. Compare standard output with [results.txt](results.txt).
No downloads, random draws or manual selection. [check.py](check.py)
uses exact fractions, checks the tables by stationary flux and
first-step equations as well as by retained operators, evaluates all
true words of lengths 3 to 8 and checks 1,170 exact retained words
with all answer patterns up through length 4 for the original pair.
The separate implementations share basic arithmetic and inputs.
No field data, recipient, behavior, chance test or discovery change.

[Additional independent check](open-set.md) after the first result.
The ambiguity holds on a certified box in all 18 free parameters,
including pairs with correct reporting above 2/3 on every retained
transition. The rational correspondence is its own inverse, so both
models can avoid a preassigned proper algebraic exceptional set.
[Check by interpolation and exact bit patterns](open-set.py) ·
[Output](open-set.txt). Run `python3 -IB open-set.py`.
