# W04 · Is the opening pace worth measuring?

2026-12-21 · @apodgaiko with Codex · local PR TBD

Exploratory falsification of an extension of [W04](../discoveries/fourth-click.md).
I know the published aggregates by date, the row 110 caveat and prior PR
summaries. I checked the S01 header and hash, not these comparisons.
[#25](https://github.com/DenisSergeevitch/whales2human/pull/25) studies
continuous rankings beyond the gate. Here keep the gate and the exact
number of alarms per recording and role. A short third gap might explain
the useful alarms even if scaling it by the first two gaps adds little.
A listener test would require independent source assignments absent here.

## Freeze before the recount

Use the pinned [S01 dialogue CSV](../SOURCES.md#s01-dominica-dialogues).
One tag per development date in chronological date order, following the
[third-gap selection](third-gap-plan.md): sw106a, sw114b, sw119b, sw061b,
sw078a, sw085a, sw090a. No spent dates. No fitting. Keep all rows of
each date together. Only the annotated call itself is the target, with
no recipient, wearer credit or claim about true acoustic endings.
Use the original counts without manual repairs. Group by exact REC and
local Whale label to hold recording context and role mix fixed.
Abstain on missing roles or incomplete prefixes. Exclude any of the
first four marks within 2 ms inclusive of another row's mark in that
REC up through click four. Reconstruct times from TsTo and positive
intervals. Other tags never vote. This cannot remove unmarked echoes.

At click four require gaps a,b >=220 ms and 15 <= c <160 ms.
Predict reaching click seven in the same annotated call when 6c < a+b.
Score nClicks >=7. A shorter row is a catalogue negative only.
In each group with K alarms, credit the K smallest c values instead,
breaking ties by earlier CSV line. This is a retrospective comparison
of selections using only opening information, since K needs the full
group. Also report the tie extremes and a null averaging hits over
all cyclic shifts of alarm flags in onset order within group (line
breaks ties). This preserves runs on a circle but breaks alignment.

Primary gain = (sharp hits minus short-gap hits) / total K. Require
at least 10 percentage points (one extra hit per ten alarms, below
a third of W04's published Dominica lift). With >=30 alarms on >=3
dates, refute that finite-sample prediction below threshold even
against worst tie breaking for the short-gap rule. Support only if
it clears threshold against best ties, exceeds shift expectation,
and remains >=10 points after dropping any one date. Else inconclusive.
Report the upper bound from sharp-only slots even if all their labels
were favorable, date deletions, and a sensitivity pooling roles and
segments within date. No call-level independence assumption.

Run python3 -I experiments/fourth_budget.py "$D/S01/sperm-whale-dialogues.csv"
with --details for all missed sevens, false alarms and disagreements.
Recount independently from original lines and compare selected IDs.
