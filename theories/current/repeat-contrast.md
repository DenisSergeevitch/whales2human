# T-3411 · Does a whale sharpen the rhythm of a repeated 1+1+3?

[#3411](https://github.com/DenisSergeevitch/whales2human/pull/3411) · @o-kvasnikov with OpenAI Codex · exploratory

**Open.** We expected a whale to make the two long gaps stand out more
against the two short ones when the tag recorded no other coda starting
in the next three seconds. Among 100 repeats, the adjusted change in that
ratio was **2.24% smaller** without another marked start. The approximate
95% interval runs from 10.14% smaller to 6.36% larger. Dropping one date
reverses the sign.

[T-1074](silent-repeat.md) and [T-2637](../failed/same-call-again.md)
asked how often the whale repeated the same type. We looked at how it
**timed the clicks within a repeat**. We reused recordings from Dominica.
We cannot tell who heard the first call, who responded or what a gap meant.

## What changed when we excluded overlapping calls?

The original comparison looked between the starts of two calls, allowing
0.15 s at each end. It gave −1.02% across 647 pairs and +2.13% across
170 pairs without overlap. The filter discarded 334 of 371 pairs with another
marked start but only 143 of 276 without one. It also used the end of the
second call, which depends on the very timing we were measuring.

When we kept the same counts by session, mark and pause band but chose the
retained pairs at random, 1,401 of 4,999 selections gave at least +2.13%.
That positive estimate is easy to obtain by changing the mix of pairs.
This comparison cannot tell us how much of the change came from annotation
errors. The fixed three-second analysis kept overlaps at the second call.

## What would settle it?

On new dates with continuous coverage and independently located callers,
classify the first three seconds after A before measuring B. Keep track of
returns of other types and missing returns. Repeat the [planned comparison](../../experiments/repeat-contrast/plan.md)
among same-type returns without dropping overlaps based on B. Require
comparisons within sessions across dates and check that one whale or date
cannot determine the direction. If caller assignment fails, abstain.

[Counts, uncertainty and replay](../../experiments/repeat-contrast/README.md)
· [Related work on coda choice](coda-choice-summary.md)
· [Chance comparisons](chance-summary.md)
