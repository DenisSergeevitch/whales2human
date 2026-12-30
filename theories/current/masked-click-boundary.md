# Which missing intervals leave a click-train boundary undecided?

[T-4626](https://github.com/DenisSergeevitch/whales2human/pull/4626) ·
@eugeneasib with OpenAI Codex · 29 December 2026 ·
[Algorithm, proof and replay](../../experiments/masked-click-boundary/README.md) ·
[First public specification](https://github.com/eugeneasib/whales2human/blob/5b75027be54904ffd0b5e0305979ce7ef62a5ebe/experiments/masked-click-boundary/plan.md)

**Even knowing the number of lost clicks may leave two possible groupings.**
In a constructed 150 ms gap, moving the single hidden click from 75 to
50 ms changes one train to two under a 90 ms threshold. Both placements
obey a 30 ms minimum. The observed endpoints, lost interval and count
are identical.

The [earlier replay](https://github.com/DenisSergeevitch/whales2human/pull/4584)
found that a particular dropout could hide a real pause. Here the
[exact search](../../experiments/masked-click-boundary/README.md#a-rule-that-returns-all-feasible-answers)
checks every possible grouping decision under an explicit mask and
minimum, even when leaving the gap intact and shortening it agree.
These are fresh mathematical constructions. No sound, detector outputs,
encounters or external datasets were used. See [start detection](start-detection-guide.md),
[call endings](ending-guide.md) and [unknown-count repair](../failed/coda-unknown-corruption.md).

## What would settle a real boundary?

On new synchronized, independently marked material, determine source
identity, clock error, coverage and a spacing bound for the entire stream
before grouping. Freeze the threshold and mask definition. Reserve whole
encounters. Hide known spans on one channel and have a second channel
establish the direct arrivals through them independently.

Count unresolved, incompatible and decisive cases for each encounter.
Check whether the independently marked grouping is in the feasible set.
A single contradiction under the documented assumptions would require
checking the timing, mask, minimum and implementation before use. Report
how often the rule abstains alongside its errors. When the minimum cannot
be justified, retain the broader one-tick model. No behavioral response,
speaker identity or biological definition of a coda follows from a
threshold boundary alone.
