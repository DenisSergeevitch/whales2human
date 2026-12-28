# Are the linked starts of a pair actually the same click?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up to the single-row sensitivity. I have seen every influence
position, counts of coincident clicks in the catalogue and the warning
in [T-3074](../../tools/coda-pairs.md) that some linked series have
different numbers of marks. I have not computed the alignment below.
A missing initial click on only one tag could shift an entire delay by
one gap. That predicts a different observation from a genuine excursion
of the whole train. Later clicks on the two tags should admit the original
delay in the latter case but a different delay in the former. This is
a measurement audit on selected data, not independent confirmation.

Keep the same 455 pairs, groups, positions, order and midpoint times,
V = 6 and E = 1. In each source row start at TsTo and add its first
nClicks−1 positive finite ICIs in order. For a malformed row abstain for
that pair. Within each pair compare **all** order-preserving one-to-one
partial matchings of those two lists in which all delays fit in a closed
5 ms interval (the width in #3074). Maximize the number matched, require
at least three. No original clock line or preferred row-to-row lag in
this matching. For each maximum matching take the conventional median
of its matched delays, averaging the central two for even size.

Record whether matching the two first clicks to each other is forced,
optional, impossible or unscored over these optima. For the previously
identified influential pairs, report every distinct median minus the
original start delay. Keep each ambiguous pair's actual set of medians.
Ask whether a one-path fit or strict alternation is possible for at
least one choice per row, then whether **every** such choice works.
Take unscored pairs as unconstrained lags occupying the original position.
Also report a conservative version retaining the original start lag
as the only option for ties in median, malformed or unscored cases.
Repeat for all groups. Compare the original positive blocks and the
incompatible one to the new classifications, and report any new
strict failures. Recount via direct subset enumeration on decisive rows.
No retuning of tolerances, no re-pairing of calls or third chronology.
