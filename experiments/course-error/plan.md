# Does an uneven search train warn of a course change?

2026-12-23 · @loglapa with Codex · exploratory, no training or reservation.
Closest [depth direction](../depth-direction/plan.md) shares both dates but asks
which way B goes after A changes pace. If erratic pursuit by A warns of
unpredictable manoeuvres by B, **unsigned** departure from B's course
should grow with A's interval scatter even at comparable pace and movement.
Shared prey, missed clicks and B already turning could mimic this. A
similarly large contrast before the cue defeats the timing interpretation.

I inspected prior findings, open titles (including #1566 on hunting depth),
file structure, tag counts and spans, no new scores. Use only
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt at ledger SHA, both directions on 2018-05-20 sw18_140a/b
and 2021-08-03 sw21_215a/b. Add 2093.46 and 13570.05 s respectively
to b sss per [companion stop](../companion-stop/companion_stop.py).
These shared-click clocks are retrospective. Each date includes all tags,
excerpts and reannotations including May S04. Both spent, separate from
#1542, #1582, #1706, #1611 and #1659. Exclude every other or uncertain date.

## One matched contrast

Sort by corrected time, first file row per time, finite time and z only.
Use positive-down metres. Split B at gaps >300 s as dive proxies from first
record, including partial runs. At every multiple of 60 s from zero within
B's span, take A's latest 11 marks through t−3 and B's through t.
Require each last mark within 2 s of its cutoff and all ten gaps in
[0.25,1.5] s (regular search proxy). Reject possible copies if any five
successive marks in these sets agree in all four gaps within .002 s
and first times within 2.5 s. Use latest z at or before each requested
time within 2 s. Require A at t−23, t−3 and B at t−60,−40,−20,0
(relative to t), all ≥100 m. No attachment, source, propagation or
hearing guarantee. A and B denote lists only.

Within B run and direction, compare every pair of eligible issues
whose A gap population SD / mean differs by ≥.05. Require absolute
differences ≤.1 s in each list's mean gap, ≤.05 in B's coefficient
of variation, ≤50 m in each latest depth and ≤10 m in each last
20 s signed displacement. Sort by time separation then earlier t,
greedily keep disjoint pairs. Matching evaluates forecasts retrospectively.
Freeze before checking B at t+20 (same freshness, no depth floor).
Drop incomplete pairs without rematching. Error is absolute difference
between next and preceding 20 s displacements. Pre-control uses same
formula centred at t−40. Average high minus low error over pairs per
date. Require ≥5 complete pairs across ≥2 B runs per date, otherwise
inconclusive. Require both date means >0 and above their pre-controls,
else retire. Show each date alone as deletion sensitivity, no trial-level
p. Rerun with b offsets ±2 s and A sampled 120 s earlier (subtract
120 from A times requested, compare copies in shifted frame). Require
positive contrasts at both extremes and primary above shifted on each
date for a lead, undefined checks inconclusive. List all misses.

## Raw arrival audit

For [S04](../../SOURCES.md#s04-may-recordings) a15/b19 and a16/b21
([#749](../two-tag-labels-plan.md), expected b minus a +1.19 and
−18.28 s), verify [hashes](../sensor-shape.sha256). In each 60 kHz mono
FLAC take absolute first differences at later sample, no padding except
initial zero. Keep strongest per successive 5 ms bin including tail,
first tie, if ≥10 times whole-file median difference. For every May
primary matched A train before outcome filtering, anchor its first mark
at every retained peak on either file. Require peaks within ±2 ms of
all other predicted times on that file and a full match in the other
file with first peaks within .1 s of expected lag. Repeat at lag +1 s
as decoy. Also count single peak coincidences within .1 s of each lag
(any b per a) as density diagnostic. No unique deployment clock from
a match alone. Require independent clip origin, direct path and wearer
evidence before attributing any arrival, otherwise abstain throughout.
Report clipping (absolute sample ≥.999). No waveform substitutes for
Azores. Run python3 experiments/course-error/test.py DATA with clall.txt
and S04/ there (numpy, soundfile). Independently recalculate key errors
from source. Stop after these checks absent new synchronized records.

### Clarification before scoring

The closest scatter forecast [#1153](../../theories/failed/click-brake.md)
shares both dates. It measured curvature *inside* the future segment.
Even a perfectly straight segment can depart from the pre-cue course.
Here an abrupt change in vertical speed followed by straight travel
would produce error while leaving the earlier curvature target zero.
The matched contrast also checks whether the difference preceded A.
Take both directions together within each date after matching separately.
Report a miss whenever the high-scatter error does not exceed the low one.
In the waveform screen a single match across the two files requires the
same 11-mark template on each, with a separate first peak on each tag.
