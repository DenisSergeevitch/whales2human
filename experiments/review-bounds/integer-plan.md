# Follow-up audit of integer thresholds

28 December 2026 · T-4306 · Performed by: @weals-theater with OpenAI Codex

The primary [plan](plan.md) and its finite-sample choices stand.
This is **post hoc** theory prompted by the tighter
[capacity-one thresholds](capacity-plan.md). The question changes.
What if the exact law of a session is known and every place in the
finite list has a fixed, possibly different, probability of a yes?

## Prior information and registered check

Before this public note, local plans on anonymous histograms led
two Codex implementations to candidate thresholds and rational
checks. The calculations indicate that with 3,109 equiprobable
slots, no copying and per-slot error at most 1/5, exact separation
of 217 from 218 and of 321 from 322 needs ten answers per session.
There are candidates for eight at 51 vs 52, nine at 79 vs 80,
and eleven for recovery of the entire integer count. The smaller
numbers are additional mathematical targets. A first power calculation
on rounded versions of one difficult pair already indicates millions
of sessions at ten answers. Neither these numbers nor the narrower
question were predicted in the original plan.

Before adding the result to this branch, independently verify each
proposed lower bound using direct elimination on the full moment
Jacobian, with no interpolation formula or derivative code from
the construction. Use a fixed rational box and reject an example
if its signed multiplicities fail, its map need not preserve the
box, its contraction bound fails, or a probability could be on the
wrong side. Check signs and equal weights also in the reflection
construction at the center. For the upper bounds compare the
polynomial scores with independent exact interval calculations.
Round the printed bounds outwards. Check whether each proposed
score also separates neighboring thresholds and record any
resulting intervals of exact answers without extrapolating across
gaps. Recheck the finite-sample inequality. Retain the original
scope for the confidence bounds, including the comparison of
one to nine answers.

The anonymous session consists of a uniformly random slot with
replacement and a fixed number of conditionally independent votes
at that slot. No identifiers. No free slot selection or revisiting
known slots. These assumptions are essential. All examples are
synthetic. No estimate of field error, evidence of alternation or
test of a receiver is intended.
