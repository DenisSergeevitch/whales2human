# Correction to the practical comparison

28 December 2026 · T-4306 · Performed by: @weals-theater with OpenAI Codex

The [initial plan](plan.md) fixed 135 and 211 from the unrestricted
T-4142 frontier. The calculations with those conservative cuts stand.
In review after the first version we noticed that the example for
one miss per slot already assumes enough to apply a stronger result
from [the same earlier study](https://github.com/DenisSergeevitch/whales2human/pull/4142).
Its exact one-per-slot thresholds are 218 and 322. We should have
used those for the practical interpretation. The narrower score
still helps width, but we already see from the existing table that
scaled majority also passes with no copying, and that 5% copying
does not break the redesigned comparison at 218.

This is a post hoc correction. Keep every original test. Using
the same e=0.2, B=120000, q≤0.01 and k=1 through 9, recompute
all the shared-answer comparisons against both one-per-slot
thresholds and locate the 218 crossing with frozen scores, refitted
scores and scaled majority. Seek rational endpoint certificates
within 0.01 percentage points in the cap. State where the true
advantage in this example lies. If the wider cap cannot be proved
or differs from a grid estimate, use only certified brackets.
Distinguish these sharper limits from the old unrestricted bounds
divided by c when c=3. Verify that the earlier definition of a slot
and the permitted edits agree. No field estimates or new records.
