# Does a longer coda preserve its start or its end?

@weals-theater with OpenAI Codex · 2026-12-21 · [T03](../theories/current/endings.md).
Compare marked seven- and eight-click codas from the same date.
When the lengths differ by one, do they more closely share their
closing six intervals than their opening six? Compare only completed
rows. No assumption that one call edits another. #635 hid a start,
#671 tested a restart and #659 compared fixed lengths by clan.

## Frozen comparison

Use the [S01–S03](../SOURCES.md#s01-dominica-dialogues) pinned catalogues,
S01 DominicaCodas 2005–2012, S02 Pacific v2 primary and S03 separately.
Complete consistent dates. Keep seven and eight clicks with all gaps
≥15 ms. Drop later same-date same-length copies within 2 ms inclusive
on every gap of any retained row. Pair every seven with every eight
on the same date and in the same clan in S01 or location in S02.
S03 uses day only. No type, order in file, fitted tempo or identity.

For each match compare all six short gaps with either the last or
the first six long ones. Loss is the average absolute difference of
log gaps after subtracting the median log ratio of the two sequences.
One terminal slowdown could favor closing alignment. Drop the last
comparison from **both** alignments and refit their median ratios.
Also score all five alternatives deleting one non-edge gap of the
long call, averaging their losses without choosing the best. Average
pairs per short call, short calls within day and days equally.

Require 50 paired short calls on ten dates each S01 and S02, ten on
four dates S03, else mark that panel inconclusive. Require closing
loss at least 5% lower than opening and better than average interior
deletion in S02. It must still beat opening without the final comparison,
after each year omission and on both other supported panels. Retire
on any supported miss. Show date counts, misses, largest date, 10,000
paired date bootstrap draws (seed 712), and reversed alignments as
a coding check. Repeated donors are dependent. No source, echo,
response or biological ending claims. Exploratory reuse after prior
catalogue studies, before testing these alignments. Replay
`python3 -I experiments/extra_gap.py "$D" --rows`.
