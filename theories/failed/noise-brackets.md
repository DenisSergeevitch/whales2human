# Can we copy one tag's ship-noise label to the other?

T-556 · @weals-theater with OpenAI Codex · 2026-12-21 · [#556](https://github.com/DenisSergeevitch/whales2human/pull/556) · [Parent T02](../current/shared-rhythm.md)

**Retire the assumption that two ways to fill the missing label always
agree.** On 31 March 2015, tag A marks a five-click coda as focal with
ship-noise class 0. Tag B has a matching nonfocal coda with no class.
The nearest focal calls on B either side carry class 1. Both answers
are proxies. The actual noise at B during that coda remains unknown.

## One case to check

Use worksheet rows in [S82R](../../SOURCES.md#s82r-recording-identifiers)
`allcodas`, counting the header as row 1. Read each tag in local
`TsTo` order. These rows pass both the original and stricter checks.

| Tag | Rows before, at, after | Starts in local seconds | Focal | URN |
| --- | --- | --- | --- | --- |
| sw090a | 7014, 7015, 7016 | 5887.6821, 5892.0869, 5897.0494 | 1, 1, 1 | 0, 0, 0 |
| sw090b | 7300, 7306, 7301 | 4438.0758, 4442.2854, 4442.9583 | 1, 0, 1 | 1, missing, 1 |

The four gaps of rows 7015 and 7306 (IDs 7014 and 7305) differ by
at most 4.4 microseconds in the table. Two other pairs, 7008/7294
and 7016/7307, have the same B minus A onset offset as the central
pair, −1449.8015 seconds at the reported precision. This checks local
alignment. Clock origin and propagation are confounded. The decimal
places establish neither measurement accuracy nor a direct path.

## Which shortcut fails?

[#345](https://github.com/DenisSergeevitch/whales2human/pull/345)
already reported label disagreements for double focal credits and
nearby distinct calls, and warned about clocks.
[#477](https://github.com/DenisSergeevitch/whales2human/pull/477)
compared timing across labelled bouts. This reuses the release and
some dates. It asks about a single focal credit aligned to a
nonfocal mark, with local labels on both sides of each onset.

The [initial plan](../../experiments/noise-brackets-plan.md) asked
whether copying A's class at coda completion would always agree with
using B's own surrounding calls. **One** counterexample with A's own
class also recoverable suffices. This is retrospective. Both the next
focal mark and a later alignment anchor use future information. No
prediction of B's behavior, perception or silence is scored.

1. Among 3,948 tagged marks on 23 tags over 14 dates, 3,863 had at least
   four clicks and complete positive gaps. Match same-date equal-count
   patterns across tags within 2 ms in every gap. Require uniqueness
   both ways within each tag pair before checking roles (308 pairs).
   Exclude any source matching another focal mark across tags even
   ambiguously (109 disputed focal marks overall). This leaves 142
   links from a binary-labelled focal A to a nonfocal B.
2. Require earlier and later reciprocal links, each within 60 seconds
   on both clocks and within 100 ms of the central offset. **118/142**
   pass, versus **0/142** for each displacement of the target anchor
   offset by ±5 seconds. This checks one type of accidental match.
   An anchor can double as a focal neighbour.
3. On each tag take the nearest preceding and following focal starts on
   that date, each within 15 seconds, with equal binary classes. Reject
   ties and missing values. Never skip a nearer call. A's own bracket
   recovers its held-out label 98/98 times. B qualifies for 31/118
   links (27 distinct B brackets), with 27 disagreements. One agreement
   lacks a qualifying A bracket. Both sides qualify for 30 distinct
   source rows, all five-click codas (150 source clicks, 26 B brackets).

| Date | Aligned | Disagreements / both brackets, a → b | b → a | Omitting this date |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 18 | 1/1 | 5/5 | 21/24 |
| 2015-03-19 (a, c) | 3 | — | — | 27/30 |
| 2015-03-31 | 65 | 1/1 | 1/1 | 25/28 |
| 2015-04-01 | 32 | 9/12 | 10/10 | 8/8 |
| 2015-04-10 | 0 | — | — | 27/30 |

Requiring complete, nonoverlapping flanks on both tags leaves **19/20**
disagreements using ends reconstructed from gaps. Changing one
condition at a time gives 16/21 at 0.2 ms, 18/20 within 5 seconds and
26/29 excluding disputed focal endpoints. Recomputing uniqueness at
a tighter tolerance can admit previously ambiguous cases.

## Why the count cannot establish an event effect

[After seeing 27/30](../../experiments/noise-brackets-checks.md),
we checked dependence. All six contributing tags have both classes
in the full focal record. Yet at least one side is constant within
**every** contributing ordered tag pair in these 30 cases. If x and
y of n labels on each side are ones, possible mismatch counts range
from abs(x − y) to x + y − 2 max(0, x + y − n). Summed across
directions, the range is **27 to 27**. Rearranging B labels within
direction cannot change the result.

Collapse reciprocal directions and consecutive same-class focal
marks into pairs of local runs. Missing labels break runs, time gaps
alone do not. Only **four** run pairs remain and three disagree.
These runs imply neither continuous coverage nor independent encounters.
Only three dates contribute and 22/30 calls come from one. A trial-level
confidence interval would give a false impression of precision.

A second post hoc check combines 0.2 ms gaps, 10 ms alignment,
5-second flanks, no endpoint disputed at 2 ms, complete separation
and one REC per local triple. **6/8** disagree across the three dates.
Pairs 7557/7652 and 7572/7667 agree, so flipping A's label also fails.

## What would settle exposure?

An unmarked class change and reversal between B's calls, annotation
reuse, a wrong caller or a different sound path could explain the
disagreement. For recipient studies leave B's exposure unknown until
independently synchronized, calibrated receiver measurements at the
arrival can test both proxies. No independent encounter split or
biological replication was attempted.

[Replay](../../experiments/README.md#noise-brackets-on-two-clocks)
uses the Project CETI workbook of Diamant, Gruber, Gero and Beguš
(2026), with field credit to the Dominica Sperm Whale Project.
Codex wrote the analysis and independently recounted the same workbook
from worksheet XML using pairwise maximum gap distances and binary
search on focal times. All 31 B-bracketed row pairs, sensitivity
counts, four run pairs and eight strict cases agreed. This checks the
calculation only.
