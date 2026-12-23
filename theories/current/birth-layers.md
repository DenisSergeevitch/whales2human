# T03 · How much can timing tell us about the next marked call?

**One timing rule reproduces all 77 successors and all 15 short gaps.**
The planned first-free rule recovered only 68 of the 77 successors.
A review follow-up reproduces @GusevV1987’s earlier
[#159](https://github.com/DenisSergeevitch/whales2human/pull/159)
on the same rows. The annotations cannot independently verify
continuing caller identity.

## Planned first-free comparison
After a correctly forecast ending, the recorded track resumed in less
than 0.6 seconds in 15/77 cases. Assigning each call to the first free
track gave 20/78. The difference of 6.16 percentage points fails the
[planned](../../experiments/birth-layer-plan.md) five-point limit.
Eight of the nine changed successors came from one recording.

## An independent way to get the same table

The [S05 workbook](../../SOURCES.md#s05-birth-encounter) from Yaniv
Aluma and colleagues exports to the **exact** Haifa CSV bytes. Skip
the title, keep every column and write the active sheet as CSV with
CRLF. [Replay](../../experiments/README.md#birth-layers) works without
Drive. We obtained both files and checked equality. [#222](https://github.com/DenisSergeevitch/whales2human/pull/222)
now reports the same S05 counts, 15/77 and 939/5,546. This check
covers only S05.

One birth encounter on 8 July 2023, 17 separate recording segments,
5,731 rows. No independent date, no training or held-out test.
[W01](../../discoveries/closing.md) uses the first qualifying gap of
at least 100 ms from gap eight on to predict at most two more clicks.
Of 96 eligible openings, 12 never triggered and 79/84 succeeded.
The raw and launch extractions agreed on every class. A *hit* here
is one of those 79 successes. Use the actual annotated last click
to measure the subsequent gap, so this is a retrospective audit.

## Which track gets reused?

Follow the next row with the same SegmentWhale in the same segment.
The plan tried two rules ignoring every label. In start and CSV row order,
use the lowest free track number, or the track freed most recently,
creating one only when all are busy. Both controls see complete
annotated spans, including any echoes or conflicting marks. The first
control reproduces 5,490/5,731 full labels. [#108](../failed/early-entry.md)
checked only layer one versus all others. [#129](role-free.md)
tested overlapping calls. Neither supplies verified identities.

| Assignment | Hits followed | Same next row as recorded | Gap ratio | Below 0.3 / 0.6 / 1 s | Next new start switches tracks |
| --- | ---: | ---: | ---: | ---: | ---: |
| Recorded | 77/79 | 77/77 | 1.01886 | 8 / 15 / 29 | 20/78 |
| First free | 78/79 | 68/77 | 1.04458 | 12 / 20 / 33 | 13/78 |
| Recently freed | 78/79 | 49/77 | 1.12639 | 13 / 21 / 33 | 15/78 |

For the last column take the first new start strictly after each
hit ends, including other labels. One hit has no such start. The
first-free rule changes seven switch decisions and recent reuse
changes 27. Changing only the assignment can change the apparent
number of answers.

| Assignment | Comparison rows followed | Below 0.3 / 0.6 / 1 s | Hit → hit | Comparison → hit |
| --- | ---: | ---: | ---: | ---: |
| Recorded | 5,546/5,646 | 516 / 939 / 1,492 | 11/77 | 66/5,546 |
| First free | 5,559/5,646 | 664 / 1,170 / 1,764 | 11/78 | 67/5,559 |
| Recently freed | 5,558/5,646 | 749 / 1,306 / 1,907 | 9/78 | 69/5,558 |

Comparison anchors have at least three clicks and no issued W01
forecast. Exclude five forecast misses and one shorter row. Across
all rows the three original assignments leave 103, 87 and 87 track ends
and exclude 0, 2 and 3 nonpositive gaps respectively. Do not bridge
those gaps. Divide each followed hit's gap by the median comparison
gap on that track in that segment. Every such hit had a reference.
Report the median of those ratios. The recorded result reproduces
[issue #173](https://github.com/DenisSergeevitch/whales2human/issues/173).
The first-free control clears the common-score (77 ≥ 50), successor
(88% ≥ 80%) and ratio (difference 0.026 ≤ 0.10) tests. Recent reuse
also misses the successor and ratio limits.

## Follow-up after review

We had described 68/77 as a limit of timing alone. That describes
only first free. As [#159](https://github.com/DenisSergeevitch/whales2human/pull/159)
showed for the labels, process each recording in onset order with CSV
row as tie-breaker. Round starts and individual intervals to nanoseconds.
Assign **one more than the highest still-active number**, defaulting
to 1 if none are active. A call ending exactly at the new start is
still active. For example, if only track 2 remains active, first free
assigns 1 and this rule assigns 3. Use complete marked spans.

| Follow-up | Identical labels | Same successors | Short gaps under 0.6 s | Median ratio |
| --- | ---: | ---: | ---: | ---: |
| Highest active + 1 | 5,731/5,731 | 77/77 | 15/77 | 1.01886 |
| Exclude touching ends | 5,729/5,731 | 77/77 | 15/77 | 1.01886 |

The review supplied the expected result. The exact reconstruction
also preserves all 78 switch decisions and the two censored hits.
A separate scan over all previous rows, using integer thresholds
and comparing to the labels only afterwards, confirmed both counts.
Strict overlap changed CSV rows 639 and 4091. This is a retrospective
property of the table. It cannot establish how the marks were made
or whether the next marked row came from the same whale.

## Where the planned first-free count changes

- In CETI23-292, CSV row 4373 leads to row 4379 after 3.36261 s
  under the recorded label and to row 4375 after 0.22950 s under
  first free. Rows 4395, 4447 and 4545 also cross below 0.6 s.
  In CETI23-294 row 5662 changes from 1.38243 to 0.01569 s.
  CETI23-280 adds one followed hit (row 1399) outside the short bin.
- Removing CETI23-292 leaves 11/49 vs 12/50 below 0.6 s. Omitting
  one segment at a time gives ratio ranges 0.940–1.259, 0.968–1.133
  and 1.095–1.160. For the recorded labels the ratio is 1.293
  for label one (62 hits) and 0.479 for label two (10). Segments
  share an encounter and consecutive transitions share rows.
  These ranges measure sensitivity, with no independent-day interval.
- Recorded gaps below 0.3 s across **all** adjacent pairs give
  524/5,628 as in [#149](https://github.com/DenisSergeevitch/whales2human/pull/149).
  Unlike that test and [#167](https://github.com/DenisSergeevitch/whales2human/pull/167)
  we leave boundaries fixed. The near-unit median can survive
  reassignment even when short joins change. Keep [T03](endings.md)
  open, including the [May waveform question](https://github.com/DenisSergeevitch/whales2human/pull/7)
  and [other boundary checks](https://github.com/DenisSergeevitch/whales2human/pull/107).

No missing clicks, identities, paths or audibility can be established
from this table. It cannot say that one whale paused or that another
responded. Independently localize the sources around the five changed
short joins with synchronized audio, blinded to the old labels and
the W01 result. Retain uncertain assignments and repeat on new dates.
