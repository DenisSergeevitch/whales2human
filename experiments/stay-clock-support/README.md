# Three of twelve openings came before enough clock matches

[T01](../../theories/current/dive-intention.md) · [#3385](https://github.com/DenisSergeevitch/whales2human/pull/3385)
· @dkandrov with Codex · [Frozen plan](plan.md) at `947f3cb22`

In [#325](../../theories/failed/paired-stay.md), a fast opening by A
predicted that B would stay below the surface layer for 20 minutes.
The timing of the clicks got 12/12 right, B's earlier descent 10/12.
But the two tags' clocks were matched using calls from the whole record.
**Only nine decisions had five or more earlier matches supporting the
same clock second.** Keeping the published outcomes and speed labels
gives 9/9 versus 8/9. This rejects universal prior clock support.
It leaves the retrospective result and its failed test of added value
(p = .25) intact.

The two extra hits have different problems.

* **2061** had zero earlier links. All 188 supporting matches on March 31
  came too late for this opening. B was already rising at about 890 m.
* **1532**, the remaining gain, had ten early matches. All precede the
  [break on 078c](../stay-witness.md#missing-time-on-078c). The check
  accepts the old second even though its projection past that break is
  uncertain. Neither gain has a matching opening marked on B. As a
  descriptive sensitivity after scoring, setting aside this unbridged
  clock too gives **8/8 each**.

## Can photographs recover March 31?

Yes, retrospectively. In the [separate photo fits](../photo-clock-090/)
we remeasured B's speed and shallow visits for the **same seven**
March 31 openings, including 2061 and 2067. With a common camera
clock, sound scored 7/7 and B's speed 6/7 at all five offsets.
Adding B's prior depth to speed also gave 7/7. Before 2061 each tag
had only one matching dive photograph. No opening had the three
earlier matches per tag required to fit the clocks this way.
The photo replay therefore adds no cases to the nine below.

## What survives

Each row groups all views of a date. Scores list sound then speed.
The final column removes that date from the screened sample.

| S01 date | Tags | Original | Retained | Leave date out |
|---|---|---|---|---|
| 2014-04-29 | 119a/b | 1,1 of 1 | 1,1 of 1 | 8,7 of 8 |
| 2015-03-19 | 078a/c | 1,0 of 1 | 1,0 of 1 | 8,8 of 8 |
| 2015-03-31 | 090a/b | 7,6 of 7 | 5,5 of 5 | 4,3 of 4 |
| 2015-04-01 | 091a/b | 3,3 of 3 | 2,2 of 2 | 7,6 of 7 |

Six of eight fast and three of four slower openings survive.
The other losses were 2067 (slow, two prior links) and 2645 (fast,
zero). Both forecasts got both right. Removing the B cutoff gives
identical original-bin counts. Even allowing A through click five
after seeing the result adds one link each at 2152 and 2227 and
none at the failures. The full-record offset used to trim B cannot
explain these three shortfalls. Among survivors the median offset
changes by up to 90.7 ms (2100). Agreement on a second need not
give the same pressure sample at 10 Hz.

The parent retained 12 of 38 candidates after 15 missing alignments,
seven shallow recipients, three incomplete records and one duplicate.
We reopened none. These four spent dates include repeated trips and
the previously scored April date. The leave-date range of zero to
one extra hit describes sensitivity, with no independent test set.
[Movement alone](../../theories/current/calf-stay.md) already fits
all twelve using descent by either animal. A shared dive schedule
remains plausible. We did not recheck pressure, attachment, source
identity, echoes, propagation or clock drift. The matching calls
cannot independently prove hearing. A stronger forecast needs
independently synchronized tags through any gaps, verified arrivals
and comparable prior movement at both tempos on new dates.

## Repeat

Use the [S01 dialogue CSV](../../SOURCES.md#s01-dominica-dialogues)
from Sharma et al. (2024), collected and annotated by Gero and the
Dominica Sperm Whale Project team, curated with Sharma et al.
Separate table terms are unclear. Download the linked file outside
the tree. Python 3.13, standard library, no manual matching.

```sh
python -I experiments/stay-clock-support/check.py PATH_TO_CSV
```

The script verifies the [planned hash](plan.md), rebuilds the clocks
and tempos and uses [#1364's published labels](../stay-witness.md#the-twelve-decisions)
derived from [S06](../../SOURCES.md#s06-depth-and-posture) by Jacobs
et al. (2024), v2, CC BY 4.0. No new sensor access. Expect
`all 12 12 10 9 9 8`. In output order the original-bin prior counts
are 10, 0, 2, 28, 61, 116, 33, 86, 0, 26, 60, 52.
Codex separately read the Markdown row IDs, converted CSV times to
integer ticks of 10⁻¹⁰ s and counted pairs within half a second of
the four published rounded offsets, reversing signs for reversed
tags. All twelve counts and all four full totals agreed. This checks
arithmetic on the same recordings.
