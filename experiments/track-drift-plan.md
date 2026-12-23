# Does one bad assignment corrupt the next three?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory, before scoring

[#636](https://github.com/DenisSergeevitch/whales2human/pull/636)
gave the correct grouping of four clicks before every target (120/127
correct). [#587](https://github.com/DenisSergeevitch/whales2human/pull/587)
supplied two completed sets of five with membership hidden. We know
those scores, marks and waveforms. Here we reveal no more labels after
the four seeds, feed assignments back, then intervene **on the
tracker**. No new continuation or intervention scores seen. A mistaken
update could contaminate both the acoustic references and the rhythm.
Stable acoustic templates could instead resist this feedback.

Use #636's 127 initial decisions on the two [S04](../SOURCES.md#s04-may-recordings)
dates. From each take four consecutive targets, including that decision.
Require three further marks in the file, each gap >6 and ≤600 ms,
nonzero ±3 ms pulse windows and no shared marks with an earlier retained
window. No replacement of rejected starts. Report missing follow-up.
This is conditional on observed marks. Never select on their row labels
or use future gaps to classify. No training or new encounters. Flag any
same-day cross-file windows agreeing on all seven gaps within 2 ms.
Exclude both in a sensitivity check.

At each mark +3 ms use the most recent two assigned clicks per track.
As in #636, compare mean absolute log peak difference and absolute log
gap ratio. Break disagreements by higher mean normalized pulse similarity
(±0.25 ms lag, ±1 ms around strongest mean deviation within ±2 ms).
Ties within 1e−9 count wrong and skip the update. Compare with freezing
both acoustic references at the seed clicks (same rolling rhythm), rolling
level plus rhythm costs with equal weights, and supplying correct histories
after each step (ignore third rows in corrected updates). Charge every
third-row target as an error. Report total hits, each step and exact
four-hit windows. Correction cannot fix a first error retroactively.

Primary intervention where the first target belongs to either track:
force it onto the wrong versus right track, then run autonomously.
Count **additional errors across the next three only**, paired within
window. Predict the wrong insertion costs at least one further error
per intervened window on average, with positive mean on both dates.
Require ≥20 interventions and ≥3 per date or call it inconclusive.
Retire this magnitude claim if either score gate fails. Compare to
the same intervention with frozen acoustic references. Report third-row
counts, both-track continuations, per-file results, recorder omissions,
miss locators and the subset incompatible with a constant-delay copy
between seed pairs (signed lag differs by >8 ms assuming ±2 ms errors).
Recount independently. Echoes, recording path and annotation choices
can mimic identity. No animal assignment, recipient or response claim.
