# T03 · Would a pulse search catch a longer call?

**No clear third pulse contradicted the four May forecasts. The search
also missed a known continuation.** Keep [W01](../../discoveries/closing.md)
as a forecast of the annotation. Whether a listener could anticipate the
actual ending is still open.

## A tempting extra click

In [Gubnitsky et al.](../../SOURCES.md#s04-may-recordings)
`sw140b_Coda_28`, row 45, a gap of at least 100 ms triggers W01 at
click 19. There is one further click in the row. When we relax the
waveform cutoff to .60, the search finds **three** pulses.

| Time after click 19 | Similarity | Closest worksheet mark |
| ---: | ---: | --- |
| 141.83 ms | .941 | Row 45 at 141.72 ms |
| 231.67 ms | .708 | Row 46 at 231.93 ms |
| 560.77 ms | .690 | Row 46 at 560.95 ms |

The last two peaks fall within 0.3 ms of the next row's marks. At .80
only the first survives. A search based on waveform similarity can cross
a worksheet boundary. This mono recording does not tell us whether the
other two belong to a second whale, a new call by the same whale or a
continuation. The focal labels here are blank. This fails the
[planned challenge](../../experiments/boundary-plan.md).

## Look for the clicks without showing the search the ending

Use the [27 audio clips and sheets](../../SOURCES.md#s04-may-recordings)
from the launch inventory (758 rows, 4,421 marked clicks, two dates).
W01 gave 12 eligible calls and eight abstentions. We knew the four
annotated successes in advance. Only the pulse search is blind to suffix
marks. Give it the five most recent arrival times through the trigger.
Search 15–600 ms later for pulses resembling two or more of those five.
Repeat 2–2.6 s later to measure matches in a shifted window. All windows
have coverage. The offline filter and snippets use samples on both sides
of a peak. They are for auditing the audio after the fact.

| May date | Clip / row | Trigger | Marked left | Pulse counts at .60 / .70 / .80 |
| --- | --- | ---: | ---: | ---: |
| 20 | 140b_28 / 45 | 19 | 1 | 3 / 2 / 1 |
| 20 | 140b_33 / 22 | 17 | 1 | 1 / 1 / 1 |
| 23 | 143a_4 / 2 | 16 | 2 | 2 / 2 / 2 |
| 23 | 143a_4 / 3 | 18 | 2 | 2 / 2 / 2 |

At .70 there were 0/2 triples on either day and 0/4 in their shifted
windows. Dropping either date leaves just two forecasts. This tiny set
cannot rule out missed clicks.

## Can we trust an empty search?

Use W01's same-date comparisons at the same click number. Two of four
forecasts had matches, one on each date. All three comparison windows
had at least three further annotated clicks within 600 ms. Require
recovery of **each** of the first three within 2 ms.

| Date | Matched windows recovered | All other eligible openings at click nine without a trigger there, recovered / marked triples | Shifted triples in those broader windows |
| --- | ---: | ---: | ---: |
| May 20 | 1/2 | 2/3 | 1/8 |
| May 23 | 1/1 | 3/3 | 0/4 |

The two control sets overlap. Some calls tested at click nine trigger
later. Keep the denominators separate. Neither day supplies five distinct
positive calls. May 20 also falls below the planned 80% recovery threshold.
On May 23 recovery is complete on just three broader positives. All
recovery counts hold at .60 and .80. The one shifted triple vanishes at .80.

The missed match is `sw140b_Coda_28` row 57 at click 17. The next three
marks are 77.52, 168.82 and 191.50 ms later. The search retained peaks at
77.32 and 191.25 ms only, even at .60. At click nine of that same call,
three strong peaks arrive about 3.4 ms before the next three marks. This
also fails the fixed 2 ms check. Multiple paths, pulse choice within a
click and overlapping trains could all affect timing. No manual reassignment
was made. A detector miss does not establish an annotation error.

A [follow-up](../../experiments/may-control/README.md) found that neither
miss has a solution just by choosing different peaks. At click 17 the
missing target is two samples from the first mark in row 58. Both select
the same filtered maximum. In a separate search from click five, only
one of twelve misses could be recovered by reordering. That row had no eligible
prefix link to the second recorder, so the paired check remains unscored.

**Next test.** On new multichannel recordings, have a second annotator
mark the whole train without seeing the rule or first boundary. Require
independent source tracks and enough known continuations on each date
to measure misses before interpreting a clean search.

[Reproduce](../../experiments/README.md#may-waveform-audit) · [T03](endings.md) · [PR #7](https://github.com/DenisSergeevitch/whales2human/pull/7)
