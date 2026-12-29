# Can two searches per gap identify the direction of switching?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Three searches in #4474](https://github.com/DenisSergeevitch/whales2human/pull/4474)
use the joint answers of all three. Suppose the same three channels
A, B, C exist, but at most two can examine a gap. Must we ever pair
the two that have no joint record? Does repeating AB and AC suffice,
perhaps by fitting the *entire sequence* of responses, or must all
three pairs occur? A large archive of the wrong pairs may tell less
than a small change in which channels get assigned.

[The gap in #4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
and [the permutation contrast of #3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
motivate the estimand. [Two additional searches in #4094](https://github.com/DenisSergeevitch/whales2human/pull/4094)
can work under a constant sensitivity condition. [#4444](https://github.com/DenisSergeevitch/whales2human/pull/4444)
allows different sensitivities without false finds.
[The chance guide](../../theories/current/chance-summary.md) separates
such a contrast from listener evidence. No shared encounters, new
observations, source attribution, recipient, time horizon or
behavioral prediction. This is a design theorem and exact synthetic
replay. It cannot move a discovery or progress stage.

## Prior knowledge

In local exploratory notes before this plan we derived a sufficient
algebraic recovery condition using all three pair types, and checked
it on the two known examples of #4474 with and without false alarms
under six channel orders. We also counted at most 24 scalar inputs
for 25 free parameters with just AB and AC if using pairs and primary
triples. This dimension count neither proves ambiguity of the sign
nor covers longer records. Treat the three-pair reconstruction as
an exploratory derivation and reproduction. The new primary question
is whether loss of BC can make even an unlimited *longitudinal*
experiment ambiguous in sign. No new sign-reversing example or
sensitivity interval for that question has been computed yet.

## Model and prediction

Take the same strictly positive stationary two-role law as #4474.
At each true transition ij the joint substochastic matrices F,
D0 and D1 give a miss or one of two primary marks. Their sum P is
row stochastic. Given a miss, each assigned search k can detect it
with sensitivity a_ijk strictly between zero and one. Each assigned
search also has one independent chance p_k in [0,1) of a false find
per gap. Report a one for any find. Draw independently conditional on
the path and primary reporting as in #4474. No inserted primary marks,
reordering, count of finds, selective stopping, timing information or
access to the actual hidden roles. Collect consecutive primary marks
from stationarity at retained events. Each gap gets either an
independent randomized assignment with every permitted pair having
positive probability, or, for a proposed negative example, a choice
based only on the recorded history and private randomization.
No second visit to the same gap with a fresh search. Include every
assigned gap, also agreements.

The target is the sign of the expected number of role changes above
the mean for uniform permutations within each true block of fixed
length n at least three. This is minus the sign of det P, with zero
kept separate, under the model in the [worked example](https://github.com/weals-theater/whales2human/blob/c2b084dc6dcf3ee65ab4e3d52927753fef3f0b2d/experiments/gap-alarms/bridge/README.md).

Prediction: two pair types can give exactly the same probability
for every finite observation, yet permit both signs. Seek an explicit
one-parameter family by varying the hub's false alarm rate and
adjusting diagonal misses while preserving the retained primary
operators and every permitted silence operator. Start at strictly
positive rank-one P near equal roles. Try the sensitivity profiles
of the primary #4474 example first. Rational probabilities only for
the example. Report a failed first construction and any choices
made in searching. Exhibit interior mechanisms with opposite signs,
the cross-pair measurement that separates them and, if possible,
why this persists on an open set. A proof that the full experiment
forces the sign under this design defeats the prediction. A small
numerical residual, a parameter count, identical low-order moments
or a failed search are inconclusive. Also check what knowing the
hub false alarm rate alone settles in the constructed family.

## Recovery and checks

For each pair design keep the joint 2 by 2 tables of endpoint marks
and no find by any subset of the assigned pair. The empty subset
gives the adjacent primary table G. For all three pair types, also
keep the 000 and 010 primary triple probabilities. Test whether
their sum alone suffices for the sign. Use each assigned pair's
full denominator. Reproduce the earlier two examples, compare to
a separate implementation and try the new candidate mechanisms.
Require actual positive solutions that regenerate every supplied
table. Report exceptions to the sufficient reconstruction test.
Never infer compatibility from rank alone. Test altered three-way
noise with the same pair margins. State what can be inferred about
independence or missing recordings from these data.

For the primary negative result compare operators entry by entry
with rational arithmetic. Check all assignments AB or AC for up to
three consecutive gaps with every primary label and exact answer
pattern. Compare with an independent positive-answer state recursion
or direct first-step equations. Check the sign on blocks of lengths
3 through 6 by enumerating true words. Keep known examples distinct
from new ones and distinguish sufficiency from necessity. Population
identification gives no finite-sample detection guarantee.
