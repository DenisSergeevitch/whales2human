# How many clicks remained when the warning came?

2 January 2027 · T-5869 · @weals-theater with OpenAI Codex · Exploratory timing audit

**At least 453 of 4,807 linked warnings had fewer future clicks than
the 200 ms column reports.** At least 71 apparent misses become hits.
In 91 cases marked as still going, the final assigned click was already
past. This makes the warning more accurate at the parent task and often
later relative to the end. The comparison concerns the snapshot of
[@Tenischev's #5825](https://github.com/DenisSergeevitch/whales2human/blob/a992548d3ebdddbce222b93dc247e8c46bb23b52/theories/current/endings-live.md).
It leaves the original [W01](../../discoveries/closing.md) score in place.

## A check by hand

On [words.csv line 99](https://github.com/Tenischev/whales2human/blob/a992548d3ebdddbce222b93dc247e8c46bb23b52/experiments/endings-live/words.csv#L99)
the 200 ms warning comes at 764 ms from the start. The table says seven
clicks remain. The 29 printed gaps of the [matched 30-click row](../../experiments/own-clicks/calls-1.csv#L82)
sum to **721.7 ms**. Even an extra 2.05 ms for all rounding still leaves
the last assigned click more than 40 ms before the warning.

One can also see the problem without matching two lists. In the same
row, the 100 ms warning at 740 ms has four clicks left and the 200 ms
warning at 764 ms has seven. As a **post hoc** check, a later printed
time by over 1 ms has a larger remaining count in six Gulf and nine
Pacific table rows, comparing any of the seven waits. This is impossible
for future counts on one fixed track.

## Why the times differ

The [reader](https://github.com/Tenischev/whales2human/blob/a992548d3ebdddbce222b93dc247e8c46bb23b52/experiments/endings-live/silence_read.py#L41)
stores a count after the last currently assigned click plus 1.6 ms.
The [warning](https://github.com/Tenischev/whales2human/blob/a992548d3ebdddbce222b93dc247e8c46bb23b52/experiments/endings-live/silence_read.py#L58-L62)
uses the later of state time and last mark plus wait. A click that
appears only in the final reading can pass between the two. The
state count can answer a different question, how many final marks
were beyond the prefix known at that time.

For a warning-time score, keep the old field and also count final
times strictly greater than `say` after selecting the live warning.
Do that only during evaluation. Retain the per-state times and stable
final identifiers to cover the rows outside this audit.

## Same assigned track, later clock

Bounds allow 0.05 ms per gap, 0.5 ms on the warning and 0.1 ms on
the two printed starts. A hit means zero, one or two clicks remain.

| Sea | Links | Counts too high | Printed hits → feasible | Already over, printed → feasible | One or two left, printed → feasible |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gulf | 3,034 | 273 | 2,773 → 2,812–2,813 | 2,536 → 2,596–2,602 | 237 → 210–217 |
| Pacific Islands | 1,773 | 180 | 1,584 → 1,616 | 1,278 → 1,309–1,315 | 306 → 301–307 |

No count was forced higher. The 39 Gulf and 32 Pacific forced hit
gains persist adding 1.6 ms to the warning. Among linked warnings
with a W01 score, Gulf 200 ms hits change from 777 to 786 of 880,
Pacific from 765 to 772 of 853. No W01 time is rescored. A separate
[design audit](https://github.com/DenisSergeevitch/whales2human/pull/5865)
checks sensitivity of a proposed repeat.

Merging connected encounters and file dates, removing any one block
leaves at least 189 and 114 excessive counts, including at least 28 and
18 forced hit gains. The [output](../../experiments/spoken-time/result.txt)
lists each block, secondary waits and the largest omissions.

**Coverage.** Of 3,280 Gulf table rows, 223 lack an exact start and
23 are ambiguous. Of 1,958 Pacific rows, 165 lack an exact start,
19 are ambiguous and one fails the consistency test. Another 287
known starts outside the table and 300 lost starts are not joined.
The matched rows cover 92 and 59 encounters. A unique match in
public tables still depends on correct joins and the same final
reading. No claim of physical silence, source, recipient, behavioral
response or numerical correction of every original row.

[Plan](../../experiments/spoken-time/plan.md) ·
[Code](../../experiments/spoken-time/analysis.py).
Run `python3 -I experiments/spoken-time/analysis.py words.csv`
with Python 3.12 at the project root and the pinned
[words.csv](https://raw.githubusercontent.com/Tenischev/whales2human/a992548d3ebdddbce222b93dc247e8c46bb23b52/experiments/endings-live/words.csv).
Integer relative times and decimal absolute clocks independently
recount every interval. Only the within-table ordering check was
added after scoring.

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell and WHOI via NOAA NCEI under its terms, and
[SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
NOAA PIFSC via NCEI, CC0. Used only #5825 and [#3250](../../discoveries/own-clicks.md)
derived tables. No source audio redistributed.
