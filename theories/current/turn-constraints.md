# Can a short stretch of the rhythm account for the whole turn?

**In the Gulf, at least 331 turns remain for every 497 observed. In
the Pacific Islands only 109 must remain for 273 observed.** Our
prediction that local changes force a majority in both seas fails.
The numbers bound the total. They do not identify particular calls
that would have to keep their shape.

[@Tenischev's #5808](https://github.com/DenisSergeevitch/whales2human/pull/5808)
found many more rows that quicken then slow than when each gap came
from a different call. On the same clear [catalogue rows](../../discoveries/coda-catalogue.md),
we kept a richer description of local timing. At each position keep
how often **two successive changes** both shorten the gap, both lengthen
it, or switch in either direction. Can rearranging the rest erase the
whole shape? This question only uses directions, once the printed
longest gap is at least 1.25 times the shortest and no adjacent gaps tie.

| Sea and clicks | Rows | Turns seen | Possible total with local counts fixed | Mean under random assignment |
| --- | ---: | ---: | ---: | ---: |
| Gulf, 6 | 656 | 354 | 288–400 | 337.22 |
| Gulf, 7 | 304 | 109 | 43–140 | 103.27 |
| Gulf, 8 | 157 | 34 | 0–56 | 29.69 |
| **Gulf, all** | **1,117** | **497** | **331–596** | **470.18** |
| Pacific Islands, 6 | 388 | 126 | 96–145 | 126.57 |
| Pacific Islands, 7 | 369 | 83 | 13–122 | 87.90 |
| Pacific Islands, 8 | 317 | 64 | 0–110 | 55.73 |
| **Pacific Islands, all** | **1,074** | **273** | **109–377** | **270.19** |

For six clicks a majority is forced in both seas. For eight clicks
**all 34 and all 64 turns can disappear** without changing a single
local count. There is still a narrower coincidence worth testing.
The Pacific total is within three turns of the random mean, but at
eight clicks 64 is above 55.73 and at seven clicks 83 is below 87.90.
Treat these as descriptions on known rows.

## What a rearrangement does

Let D mean the gap shrinks, U that it grows. DDDU and DUDD give one
turn in two rows. DDDD and DUDU give none. Both sets have the same
pairs in each successive position. Conversely, two DDUU rows cannot
change under that rule. We keep lengths separate and hold low-range
rows and adjacent ties fixed as misses. There are 90 and 13 such rows
respectively in the Gulf and 130 and 10 in the Pacific.

At each step the [analysis](../../experiments/turn-constraints/analysis.py)
tracks how many rows can still complete a clean turn. A row starting
U or switching back to D cannot do so. The two groups currently at D
and U can each take any allocation of their outgoing edges consistent
with the observed numbers. Thus every state transition in the
[plan](../../experiments/turn-constraints/plan.md) is attainable. Keeping
the least and most already rising for each still falling count suffices
because both bounds increase or stay flat as more are already rising.
Random assignment deals outgoing edges uniformly within a direction
at each position. The mean counts are exact before rounding. These
are constraints on sign sequences, with no requirement to retain
individual durations or pass the detector anew.

## How much does grouping matter?

* Removing each joined date block in turn leaves the Gulf minimum at
  60.2–74.1% of turns seen and the Pacific minimum at 33.3–47.6%.
  Removing the largest block leaves 250/415 and 117/246 respectively.
  There are 85 and 42 blocks. Eight Pacific clear rows without UTC
  times use the recording date for grouping by recorder-day and stay
  linked by recorder for deletions.
* Keeping each recorder-day separate as well raises the minimum to
  427/497 and 183/273. Even pieces of longer rows then give 40/52
  and 32/40, against 26/52 and 5/40 when pooled. Small cells can leave
  little room to rearrange anything.
* The reverse shape, slowing then quickening, can vanish in both
  pooled panels (42 and 24 observed). That asymmetry is compatible
  with the very local constraints studied here.

The grade itself selects on neighboring clicks. Echoes, other callers,
and omitted endpoints such as those investigated in
[#5801](https://github.com/DenisSergeevitch/whales2human/pull/5801)
remain possible. These ranges describe selected rows and say nothing
about actual caller identity or intent. Test eight-click rows with
independently marked boundaries on new dates, against local direction
counts and matched pieces of ordinary click trains.

## Replay

Run `python3 -I experiments/turn-constraints/analysis.py` from the
repository root. Standard library only. [Counts and exclusions](../../experiments/turn-constraints/result.txt).
A separate integer optimization enumerated all 16, 32 or 64 sign
sequences, used one nonnegative integer multiplicity per sequence,
and imposed the position-specific pair counts as equalities. Both
extremes agreed for every pooled length, sea, grade and direction.
During verification the first printout repeated the main column for
the pooled mirror. Passing the mirror flag corrected just those four
lines. No decision rule changed.

[Fixed plan](https://github.com/weals-theater/whales2human/blob/a376dbb550f3d489bc709084795db9f3677b18cb/experiments/turn-constraints/plan.md)
· [#5845](https://github.com/DenisSergeevitch/whales2human/pull/5845)
· @weals-theater with OpenAI Codex, 2 January 2027.
Exploratory audit of public exports by @Tenischev. BOEM, Cornell
University and WHOI ([SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings))
and NOAA PIFSC ([SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality))
via NOAA NCEI. No audio or S02 used.
