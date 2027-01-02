# Can even two lines carry the marks?

28 December 2026 · @weals-theater with OpenAI Codex

Post hoc extension to [#4494](https://github.com/DenisSergeevitch/whales2human/pull/4494).
The unrestricted minimum of 508 changes and the 97 changes in
pair-compatible blocks are known, as are all six unrestricted
summaries, including a largest block of 26 marks. No comparison
with a limit of two lines or more has been computed yet.

A two-state model like [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
can describe **roles** even when two nonoverlapping **individual**
sequences do not suffice. [#4407](https://github.com/DenisSergeevitch/whales2human/pull/4407)
separates those questions on labeled Dominica records. In this
anonymous Pacific test, can all the marks even fit on two lines?

Keep the [initial plan](plan.md) and [replay note](clock-note.md).
For each of the same six panels, report block counts by minimum
number of lines and the minimum row deletions to fit on each
positive number of lines up to the observed maximum. Report date
support for needing more than two lines and deletion totals when
omitting any one date. As before, disjoint blocks can reuse lines.
No costs on line changes for this check.

An independently testable obstruction is three spans every two of
which must overlap. Count blocks needing more than two lines in
which **no** such triple exists. Ask if at least two dates in the
main panel contain this stronger obstruction. Report the answer
even if no date does. The joint adverse panel tests sensitivity.
Verify by independent forward/backward scheduling, exact placement
checks and synthetic boundaries. No inference about simultaneous
speakers beyond the nonoverlap and shared-clock assumptions.
