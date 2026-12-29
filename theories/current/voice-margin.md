# T-4445 · How many calls support a relative arrival order?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [PR](https://github.com/DenisSergeevitch/whales2human/pull/4445)
· [Recount and replay](../../experiments/voice-margin/README.md)
· [Proof](../../experiments/voice-margin/proof.md)

**A majority survives without reusing a call, but 90% agreement does
not always survive.** In [@aklto's #1940](cross-view-callers.md) two
tags record the same calls. The pulse-interval rule labels a call
as closer to one or the other wearer's expected pulse signature.
Compare the difference of the two arrival times across two calls
with opposite assignments. Does their relative order favor the
rule over reversing its labels?

I reproduced **73 agreements in 77 nonties** using binary64 arithmetic
on [S19A](../../SOURCES.md#s19a-retagged-deployment). Exact decimals
give **72 in 76**. One borderline comparison becomes a tie under
the original 0.1 ms threshold. Either fraction exceeds 90%. The 76
comparisons use 38 calls from four excerpts on one previously used
date. At most 13 comparisons can be kept with no call reused. Among
all such maximum sets the least agreement is 11/13 at equal rates,
or 9/13 allowing the clocks to differ by 20 parts per million.

### Different kinds of error

In the full graph, with that rate uncertainty, it takes seven changes
of call assignment to erase the direction, eight if the two totals
within each excerpt must stay fixed. Keeping all assignments, a
coordinated timing shift of up to 176 microseconds per reading can
already yield equal counts of agreement and disagreement. At 175
microseconds every allowed shift still leaves a positive difference.

An [exploratory extension](../../experiments/voice-margin/coverage-plan.md)
tests false matches and missed calls separately. Removing 13 whole
calls can erase the direction. Adding seven hypothetical calls with
unrestricted offsets and opposite-role comparisons can do so too.
These are conditional limits on a graph. They do not measure error
rates or prove physical feasibility.

### What would establish a source?

Only one comparison clears the [motion screen](two-tag-order.md).
The [known faults](../../tools/known-faults.md) include shared
clicks, timing breaks and pulse errors on other voices. Relative
arrival cannot distinguish an actual wearer from a close companion
or verify a recipient. Before treating these labels as a source for
a [switching count](https://github.com/DenisSergeevitch/whales2human/pull/3974)
on [two incomplete lists](https://github.com/DenisSergeevitch/whales2human/pull/4005),
a study needs independent caller positions, calibrated timing and
new dates.
