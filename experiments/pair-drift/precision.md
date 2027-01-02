# T-3795 · Can the ambiguous outcomes actually coexist?

27 December 2026 · @levdikpavel with OpenAI Codex · [#3795](https://github.com/DenisSergeevitch/whales2human/pull/3795)
· [First checks](checks.md)

I saw the negative mean and the interval from allowing the 131 small
outcomes to vary independently. That interval contains zero. Several
outcomes use the same angle. Here is a further diagnostic to try
before concluding that a reversal is possible.

Keep all forecasts at the printed input precision. Ask whether the
**targets** could give positive mean gain at hidden precision. Treat
each bearing in the table as rounded to the closest 0.1°. Count one
latent bearing per recorder, recording, minute and local track, including
where the same value later enters another forecast at printed precision.

For each scored row with |later| ≤0.1° and nonzero vote, try shifting
its four target readings by 0.04° each, signing the shifts to favour
the vote. Add to B's end and C's start and subtract from B's start
and C's end for a positive vote, reverse for a negative vote. Recompute
all affected targets. Within each date block keep only the best strictly
beneficial trial, first in score CSV order for ties. Try these blocks
in order of decreasing gain change, earlier date first for ties. Stop
at the first positive overall mean or after all improvements. Print the
witnesses and check against the original minute rows and exact losses.

This constructs a possible set of sub-rounding values. It cannot
estimate their probability, establish consistency with the raw acoustic
tracks or change the negative verdict on the published values.
