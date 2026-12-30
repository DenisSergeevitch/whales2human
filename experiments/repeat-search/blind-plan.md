# Common failures even with the correct switch rate

28 December 2026 · @weals-theater with OpenAI Codex ·
[Earlier plan](plan.md)

Post hoc extension. The initial repeated-search tests have already
recovered the paired examples, shown that one pair type need not
identify the sign, and produced a failure with a shared class of
missed repetitions invisible to all searches. In that last example
the true switch rate and total missed fraction differed between
the two models.

**New question.** Assume only repetitions of the same true role
can have this extra shared failure. Suppose the exact fraction u of
all true steps in that class is known independently, together with
the complete recorded law under all allowed searches and plantings.
Can we identify both the true adjacent change rate and the sign of
its comparison with a shuffle? [#4508](https://github.com/DenisSergeevitch/whales2human/pull/4508)
obtains a separation by pooling outside sources. Here there are two
roles only. No recordings or field estimates.

**Analytical lead before the added check.** Delete invisible
repetitions to form an effective two-role model satisfying the
independence assumptions. The total rate of changes seems to scale
by 1−u. The true stationary shares can still vary according to
which role supplied the invisible repetitions. Seek exact bounds
on the resulting determinant. For the numerical example take
u=1/10. Set the effective switch probability in each direction
to (1/2−u²/4)/(1−u) with the other inputs of the unshifted
boundary example. Compare half the hidden mass in each role
to a split of 1/20 and 19/20. Require strictly positive event
probabilities and the same natural, planted and alarm inputs
conditional on visibility.

**Checks.** Verify effective recovery with any two pair types,
all ordinary and hidden-label tables through depth two by direct
absorption, and the full all-depth equality by products. Independently
enumerate true paths of lengths 3 to 8 for both models to check
the sign, the change probability and the expected permutation
reference. Withhold sharpness without admissible constructions for
all proposed shares. Any discrepancy in the stated observations
defeats the example. Mention exactly which extra role information
would resolve this ambiguity.
