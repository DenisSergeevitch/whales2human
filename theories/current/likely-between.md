# When two clear calls have a likely call between them

**A positive association between successive click counts can reverse
in both seas if we admit up to two selected likely calls per recording
and day.** Choosing among the same candidates uniformly leaves a
positive average. The reversal is possible and deliberately constructed.
The data do not establish that it happened.

[@Tenischev's #5808](https://github.com/DenisSergeevitch/whales2human/pull/5808)
found that a call with many clicks tends to follow another with many,
relative to random ordering. We reproduce both figures on the same
clear [catalogue rows](../../discoveries/coda-catalogue.md). The
[T-4159](cross-ocean-seq-nclicks-lag1-perm.md) result on earlier archives
is untouched. In these two tables some omitted rows already carry a
grade of “likely.” [T-3854](missing-neighbour.md) asks a related
question with two tags.

| Which likely rows enter | Gulf of Mexico | Pacific Islands |
| --- | ---: | ---: |
| None, as published | +0.148693 | +0.109599 |
| Up to one per cell, all possibilities | +0.021265 to +0.234879 | +0.002492 to +0.205176 |
| Up to two per cell, all possibilities | −0.022811 to +0.279976 | −0.042058 to +0.252183 |
| Uniform choice of two where available, otherwise all offered | +0.156081 | +0.125775 |

A cell is a recording on a recorder-day with at least eight clear
calls and more than one click count. All cell memberships and weights
stay fixed. The score is the adjacent product of centered click-count
ranks summed and divided by the sum of squared ranks, plus 1/m for
random order among m calls. Ranks, ties and m are recalculated after
every admission. Cells have equal weight within a recorder-day, and
recorder-days have equal weight within a sea. The ranges give attainable
extremes, without asserting that every value between them can occur.

## What changes the answer

* **Gulf.** The 84 cells on 53 recorder-days contain 3,101 clear
  rows. There are 1,269 likely starts strictly between clear starts,
  interrupting 816 of 3,017 links. The minimum at cap two uses 139.
  In recording 20180925_003207 adding CSV lines 173 and 175 to nine
  clear rows changes +0.06405 to −0.20369.
* **Pacific Islands.** The 101 cells on 29 recorder-days contain 2,302
  clear rows. There are 1,091 likely starts interrupting 664 of 2,201
  links. The minimum uses 163. In recording 20110428_100115 line 6
  alone changes +0.07864 to −0.00837.
* [All minimizing insertions](../../experiments/likely-between/result.txt)
  are given by CSV line, including the header as line 1. The choices
  are compatible because every candidate belongs to one cell and all
  weights are positive and fixed. Thus adding the cell minima with
  those weights gives the sharp overall minimum. The maxima follow
  the same way. The insertion counts describe witnesses to the
  extrema, not the fewest changes needed to cross zero.

Removing any one joined date block leaves the two-row minimum below
zero, from −0.03370 to −0.01306 in the Gulf (51 blocks) and −0.05195
to −0.03009 in the Pacific (28). Dropping the largest gives −0.01985
and −0.05195. With just one insertion allowed per cell the Pacific
minimum already reaches −0.00812 if its largest block is removed.

The two-row limit tests a small expansion of each eligible sequence.
It does not bound the actual number of missed calls. The uniform
comparison also makes no claim about error rates. Different callers,
echoes, overlapping rows and unmarked events can all affect apparent
neighbors. A decisive check needs a continuous, independently graded
sequence, with the intervening marks judged without seeing which
ones increase the score.

## Replay

Run `python3 -I experiments/likely-between/analysis.py` from the
repository root. Standard library only, no sound. The
[program](../../experiments/likely-between/analysis.py) uses exact
fractional scores. A separate calculation with sorted start masks and
SciPy midranks agreed to six decimals for all bounds and uniform means.
No changes to the [plan](https://github.com/weals-theater/whales2human/blob/5401b50ec0f8b7cfd48d3d0f50babad681e3d52f/experiments/likely-between/plan.md).

Exploratory reanalysis by @weals-theater with OpenAI Codex,
2 January 2027 · [#5848](https://github.com/DenisSergeevitch/whales2human/pull/5848).
T-5722 public tables by @Tenischev from
[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell University and WHOI, and
[SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
NOAA PIFSC, via NOAA NCEI.
