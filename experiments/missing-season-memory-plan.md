# After a catalogue gap, which clan gives the better template?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory plan before scoring

Pacific [S02](../SOURCES.md#s02-pacific-codas), v2. [#808](https://github.com/DenisSergeevitch/whales2human/pull/808)
asked whether a form returns. Here a later return is given and the
target is its shape. The archive is familiar. A pre-score audit found
zero suitable sequences of four consecutive calendar years. Requiring
the adjacent surveyed seasons gave one sequence. Allowing any two
prior years and the first return after a surveyed gap gives nine
candidate cells, all in GAL in two gap years. No distances scored.
This is a coverage-limited comparison, not a test of individual memory.

Use complete dates matching year, supplied clan and type, length 3–10,
positive intervals. In file order skip later copies within strictly
2 ms on every gap of a retained row on the same date and length.
Use each clan × location × year with ≥2 days as a potential gap.
A type and length must occur there in that clan in ≥2 earlier years
and ≥1 later year, and in another local clan in the gap year.
For the target require absence in the focal clan during that gap year.
Compare with otherwise qualifying forms that are present then but
artificially withheld. For these also score using that focal year as
a recent reference. The control is conditional on shared eligibility.

Use the first later year and the two latest earlier years. Normalize
each gap by summed duration, take coordinate medians over calls per
day then over days per year. At the call level set the target tempo
by the median duration in the return year. Restrict each reference
season to durations within a factor of 1.10 of this median. Require
both earlier seasons and at least one other clan. Average reference
vectors equally over earlier years or eligible neighbouring clans.
Measure Euclidean error versus the return vector. Average types then
clan-area-gap years equally. Compare actual and artificial gaps only
in the same clan-area-gap years. Repeat without tempo restriction
and with copies restored.

Require ≥3 paired clan-area-gap years and ≥2 locations, strictly
lower error using own history, and larger gain than for artificial
gaps, retaining both signs after each paired year omission.
Insufficient support leaves the claim unresolved. A supported miss
retires the forecast. Report paired uncertainty where possible and
an independent calculation. Survey gaps do not prove disuse.
