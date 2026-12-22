# Does the ending stretch in proportion to the opening?

@weals-theater with OpenAI Codex · 2026-12-21 · [T03](../theories/current/endings.md).
For two completed five-click rows in the same labelled class, use
the ratio of their two opening spans to transfer the partner's last
gap. Does uniform time scaling beat no change and a partial change?
#659 tested clan persistence, #690 changed libraries, #694 paired
continuations. Here compare three fixed exponents, not identities.

Use the familiar pinned [S01–S03](../SOURCES.md#s01-dominica-dialogues)
catalogues. Complete consistent dates, S01 DominicaCodas 2005–2012,
S02 v2 primary. Keep five clicks, four gaps ≥15 ms, no later same-day
copies within 2 ms inclusive on every gap of a retained row. Group
by day and location (S02) or day and clan (S01), then published type
(exclude empty, unassigned and NOISE labels). Within each group sort
by first two gaps summed, ties by line. Pair shortest with longest,
second shortest with second longest, etc., never reusing a row.
Require ratio of sums ≥1.10. Labels and survival can encode the answer.
Separately repeat **without types**, including S03, grouping instead
by whether min(first two gaps) ≥1.5 times the third gap. The last gap
cannot affect this division. This remains retrospective.

Predict the longer-opening row's final gap from the shorter one's
unchanged, multiplied by the opening ratio, or multiplied by its
square root. Score absolute natural log error. Average pairs within day
then days equally. Also transfer the third gap as a positive comparison
using only the type groups. Require 50 pairs over ten dates per
S01/S02 primary, ten on four for S03, else panel inconclusive.
Require proportional transfer to beat **both** by ≥5% in typed S02,
still beat unchanged after each year omission and beat unchanged in
typed S01 and every supported untyped panel. Retire on a supported
miss. Give omissions, exclusions, individual failures, paired date
bootstrap (10,000 draws, seed 714) and independent replay. No fitting,
listener, caller or live forecast. Prior type and length support seen.
`python3 -I experiments/tempo_scale.py "$D" --rows`.
