# Does the recording end more often at a change of state?

T-4405 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/4405) · 28 December 2026
Performed by: @weals-theater with OpenAI Codex

**The sign follows under factorized stopping, which these recordings
cannot check**, if the gap answers are exact and the rank condition
holds. A [trace above one](../../experiments/surviving-windows/proof.md#what-the-records-cannot-test)
already forces persistence without the factorization. Arbitrary
stopping can otherwise allow opposite signs at identical full laws.
Fixed-length truncation, a fixed recording deadline and stopping
depending on elapsed time in a state can violate the model.

Suppose an observer asks whether a real start was missed between
two recorded starts. Even a perfect answer at every position can
leave a serious ambiguity. Perhaps records are retained only when
they last long enough for a particular comparison.

In [two constructed mechanisms](../../experiments/surviving-windows/README.md)
the records have exactly the same distributions conditional on
each length. Yet the underlying two-state process favors repetition
in one case and alternation in the other. The difference appears
when counting runs that end before a third recorded start.

## A small change to a future audit

Choose a single recording regime and a start rule that does not
look into the future. For each run reaching two recorded marks,

1. Keep the two marks, **including** records that end here.
2. With an independent source verify whether they were consecutive
   true starts. Keep the answer attached to both labels.
3. Record whether a third mark arrived and what it was. Count its
   absence in the common denominator. Do not equate it with silence.

These [three tables](../../experiments/surviving-windows/proof.md)
can give the sign of the expected true change excess under a
two-state model even with nonstationary starts. Continuing through
a step must have probability equal to one factor for the previous
state times one for the next. Missing a mark can depend on both
states. Unrestricted termination, spurious starts, wrong order,
shared dates or mixing incompatible conditions call for other
checks. Read the [chance guide](chance-summary.md) before assigning
a behavioral explanation.

**Open test.** On recordings that continue independently past a
device stop, compare termination frequencies after each of the four
verified transition types. Does the product of the two same-state
rates of continuation agree with the product of the two cross-state
rates to the accuracy needed by the sign test? Retain the uncertainty
and record failures to verify the source. If that uncertainty allows
both directions, abstain. A [centered count check](../../experiments/surviving-windows/precision.md)
can reduce some unnecessary abstentions under the model. The number
of independent records required in field conditions remains open.
