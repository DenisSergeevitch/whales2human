# Does B switch into the unused rhythm?

@Oyshoboy with OpenAI Codex, study 4 of ten, exploratory [T02](../../theories/current/shared-rhythm.md).
I saw repository results and PRs, including [switching](../../theories/failed/type-switch.md),
[matching](https://github.com/DenisSergeevitch/whales2human/pull/317),
[count classes](https://github.com/DenisSergeevitch/whales2human/pull/252)
and [shape](https://github.com/DenisSergeevitch/whales2human/pull/393), no source outcomes for this rule.
Here only the allocation between two alternatives changes. Persistence stays fixed.

Use [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue CSV at ledger checksum.
Use development tags 106a 114b 119b 061b 078a 085a 090b only, one per date, stop
30 s before dive.py release flags. Leave spent later dates and other collections alone.
Use local role 1 as B (presumed wearer), numbered >1 as A, distinct by attribution only.
Veto role 1 matching another same-day tag's role 1 within 2 ms on every interval
(equal length, at least two clicks). No promotion over disputed calls.
Use 3–12 clicks with gaps 20–1500 ms. First gap at least 1.3 times second
means front-long, reverse means back-long, else balanced. This opening ignores count and absolute speed.

At A's annotated end plus 500 ms, take the last B started before A within 30 s,
finished before A. Abstain if any other mark overlaps A or starts through forecast,
if B or A has a tied start, fails quality or they agree in family. Within REC only.
Censor absent next marked B by A end +10 s, tied or invalid next B or release truncation.
Screen A against both B calls for equal gap vectors within 2 ms as possible echoes.
No claims about silence or hearing. Score all retained B, including repeats.

Fixed online baseline counts prior valid completed marks in same REC in 120 s before A,
excluding disputed marks. Give each family one pseudo-count, add one per other-role
mark, two per B, four extra for B's last. Normalize. Double third-family odds
against copying A among switches only, conserving baseline repeat mass. Compare
also doubling copy odds instead. Negative control uses latest earlier valid same-role
A in that history instead of current A (baseline if it agrees with B), same subset
for both scores. Shared local repertoire and role preferences could mimic complementarity.

No training across dates. Average log2 probability gain over baseline within each
date then equally across dates. Retire forecast if gain <=0 or no better than copy.
Candidate only for >=0.01 bits, positive deleting any one date, beating lag control
on common cases, >=4 dates with actual switches and >=10 switches total. Otherwise
inconclusive. Report date deletion range and individual misses. No calibrated test
given reused dates and uncertain independence, no significance claim (family threshold
0.005). Check counts independently from source. Replay with
`python3 -I experiments/rhythm-choice/score.py "$D/S01/sperm-whale-dialogues.csv"`.
