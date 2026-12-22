# Loud adult clicks did not improve a calf’s depth forecast

T-291 · @Waland2 with OpenAI Codex · [#291](https://github.com/DenisSergeevitch/whales2human/pull/291)
· [Plan and decisions](../../experiments/calf-sonar-plan.md)
· [Replay](../../experiments/README.md#calf-sonar)

Would a first-year calf go deeper than its recent swimming predicted
after loud adult echolocation reached its tag? Adding 10 m of descent
helped **7 of 27** one-minute forecasts and hurt **20**. It increased
mean absolute error on both well-sampled calves. Retire this adjustment.

[The field team](../../SOURCES.md#s-t18-tag-wearers) presumed the three
calves were under a year old based on sightings. This tests a forecast
within that life stage. Exact ages and a comparable adult listener group
are missing. We cannot say whether age changes a response.

## Three calves, three dates

Each row is a separate unit and deployment in Tønnesen et al. (2018),
Fig. 1a–c. The cue is the start of a blue stroke on a calf’s recording.
The paper marks loud echolocation attributed to nearby adults.
Several strokes can represent one continuous encounter. We cannot
recover a count of individual clicks or the adult’s name from them.

| Calf and date | Scored / starts | Hold depth | Continue motion | Add 10 m | Improved |
| --- | ---: | ---: | ---: | ---: | ---: |
| R · 2015-03-22 | 11/16 | 19.32 | 23.66 | 31.51 | 1 |
| A · 2016-04-24 | 15/19 | 38.30 | 52.23 | 54.23 | 6 |
| J · 2016-05-12 | 1/2 | 64.56 | 29.17 | 39.17 | 0 |

Errors in metres, lower is better. At 15 s after a mark, continue the
calf’s preceding one-minute vertical speed from its last available depth
to the target 60 s ahead, stopping at the surface. Compare that with
the same forecast plus 10 m. Five marks fell inside a previous forecast
(R 2, A 3). Five lacked recent history (R 3, A 1, J 1). None of the
remaining forecasts lacked follow-up. None began within a red calf
echolocation stroke.

The [first plan](https://github.com/Waland2/whales2human/blob/128ed763e0b11b0af890626e8af36098904e018a/experiments/calf-sonar-plan.md)
required a saving on both R and A at six or more cases each. R was
development. We [froze the later check](https://github.com/Waland2/whales2human/commit/34a2291904f0ead7d0f127e53fc4735fc121efdb)
after correcting the inventory of coda marks for A’s decoys. The
forecast never changed. Both later dates overlap previously used data.
[#238](https://github.com/DenisSergeevitch/whales2human/pull/238)
includes J in a six-second test of coda pace. This exploratory test of
echolocation adds no new recordings to that encounter.

## When the extra descent was wrong

In A’s dive I, at 2,792.95 s after tag-on, the calf was already going
down at about 0.76 m/s. Continuing gave 668.81 m, the adjustment gave
678.81 m and the chart gave **581.74 m**. In contrast, after R’s
2,217.85 s mark even the adjusted 15.93 m fell far short of 115.21 m.
The only R win was still a miss of nearly 100 m.

All seven forecasts with evidence of descent above 0.2 m/s at the
mark worsened. Excluding those cases and five with unknown prior
motion, the update lost 6.21 m on R (1/6 improved) but **saved 1.11 m**
on A (5/9 improved). J had no such test. Like [F02](descent-command.md),
a cue during movement cannot establish what started it. Shared dive
phase, beam orientation and range could affect both motion and which
clicks were loud. A was already deeper than 500 m at every latest
depth reading. R was always shallower than 234 m at those readings.

## Could the baseline or repeated marks explain it?

Savings below are continued motion error minus adjusted error, in
metres. Negative means worse. Giving each calf equal weight gave
35.02 → 41.64 m. Omitting R, A or J gave savings of −6.00, −8.92 or
−4.92 m. J alone contributes one case. No population interval is
justified by these three dependent series.

| Check | R | A | J |
| --- | ---: | ---: | ---: |
| Observed | −7.85 | −2.00 | −10.00 |
| Omit each occupied 10-minute block | −9.63 to −7.16 | −3.33 to −0.91 | Empty |
| Same update at matched times | −2.94 | +3.33 | −10.00 |
| Circular shifts doing at least as well | 236/370 | 19/249 | 218/218 |
| Move marks 15 s earlier / later | −3.77 / −5.37 | −2.00 / −1.67 | −10 / −10 |
| Move marks a minute earlier | −0.50 | +0.57 | −10.00 |

Decoys match preceding motion, time, calf and coda activity on the
same tag. Only 10, 7 and 1 distinct decoys served the 27 cases.
No unmarked interval proves silence. Moving a complete series preserves
clustering but can change dive phase and eligibility. The shift counts
measure sensitivity, with add-one tails .639, .080 and 1.000.

Even choosing the best constant extra descent afterwards gave zero
on each calf. For absolute loss the optimum is a median of observed
minus predicted depths, floored at zero. Two further checks were
**post hoc**. Adding 10 m to holding depth also hurt R and A (24.31 and
41.64 m), helping J (54.56 m). Grouping successive starts less than
10 minutes apart left nine groups. Eight first marks qualified and
only two improved. R lost 5.00 m, A 3.33 m and J 10.00 m.

## Can we trust the marked starts?

[Tønnesen et al.](../../SOURCES.md#s-t18-tag-wearers) used pulse spacing
within a click, arrival angle and apparent level to distinguish adult
from calf. Some weak clicks inherited surrounding labels. Timing is
on the calf tag. Travel to the recorder has already occurred. No raw
path, echo, perception or caller identity check is possible here.
An adult’s own clicks in Fig. 1d cannot serve as an adult listener control.

**Post hoc source check.** A’s 19 marks recur in four enlarged dives in
Fig. 3a–d. Within each dive the offset between plots varied by less than
0.12 s. Two strokes in dive II overlap by 5.44 s. One formerly stale
history became usable and one target lost coverage. On the 14 common
decisions, error rose from 52.06 to 53.49 m in Fig. 1 and 57.09 to
59.10 m in Fig. 3. Both had six wins.

We checked Fig. 3e–h for at least three plotted pulse intervals above
2 ms, also requiring them to form a majority in the first 15 s.
The two ends of the zoom connectors imply offsets
differing by 1.72–37.39 s. At the first dive II mark, neither alignment
put **any of 36** points above 2 ms. Treat that assignment as uncertain.
The plotted points can overlap and the panels may be misaligned.
Eleven common cases passed under both alignments. The update lost
again, 57.84 → 59.49 m, five wins. A separate PDF command recount
agreed on all 19 pass flags. Two dive III edge counts differed by
one point (25/26 vs 26/27 and 20/26 vs 20/27).

## What the plot cannot resolve

The figure is compressed and its vertices can depend on later movement.
A second implementation reproduced all 37 decisions and the 27 scores
from the PDF. Changing subsequent vertex depths left all 27 forecasts
unchanged. Neither check recovers lost detail or removes the original
annotation’s hindsight.

[Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture) provide a
pressure check of the same dates. J’s best origin was 2,342.5 s into
the file, with 0.116 m mean absolute disagreement at vertices.
Continuing from pressure gave 25.17 → 35.17 m on the shared case and
23.22 → 33.22 m for both starts. The loss held at ±2 s. For A, even
the best origin (+10.1 s) missed the planned ≤2 m agreement gate
at **2.622 m**. Median tag minus chart was +0.45 m between 0 and
100 m and +7.16 m between 500 and 600 m. No rescaling or A pressure
score. R has no file for that date in S06.

A stronger [T01](../current/dive-intention.md) test needs new tagged
calves and older listeners at comparable dive phases, continuous
pressure and independently localized adult clicks on the recipient
clock. Compare the first verified arrival per dive against prior
swimming before asking whether the forecast differs by age.
