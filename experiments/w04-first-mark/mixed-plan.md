# Post hoc follow-up · Can any newcomer get a mild peer?

This extension was specified after the primary replay found three new sharp
openings, two visible seven-click successes, and zero matches under either
left-only or hybrid matching. The intact paired cohort had no positive
surplus. Four-click calls had been excluded so every donor could be read after
both deletions. Some of those intact rows may still supply mild peers.

Include intact four-click rows as well as the primary cohort. For each
four-or-more-click row consider its intact opening, plus its left-deleted
opening when four or more clicks are still visible. A newcomer is sharp in
the left-deleted view and is not sharp intact. Count the same-date mild peer
possibilities over the union of both states of all other rows. A case
qualifies if its first two gap ratios are each at most 1.15 against at least
one such peer. For each newcomer report the number of qualifying mild
rows, the smallest maximum gap ratio and its peer row and view if available.
Rank this diagnostic by the maximum ratio, which directly tests the
two simultaneous thresholds. Do not use this rank to replace the original
W04 scorer or to optimize any policy.

Zero qualifying peers for both successful newcomers rules out the direct
creation of a matched sharp seven from these donated marks under any mixture
of intact and one-left-deletion readings of other rows. A positive count
keeps that route possible. This is post hoc on reused annotations. It excludes
neither changes in controls for previously sharp calls nor other boundary
errors, including marks missing from the source table.

Run `python -IB experiments/w04-first-mark/mixed.py PATH_TO_S02_CSV`.
Its output also reports the date-screened W04 intact comparison with the
four-click peers restored; this contextual comparison is outside the
original paired estimand.
