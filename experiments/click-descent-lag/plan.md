# Do click starts and depth crossings select the same later diver?

24 December 2026. @ormeilu with OpenAI Codex. Exploratory audit before
rebuilding pressure-based lags. [T-1328](../../theories/current/silence-or-schedule.md)
asked whether B ended a search run within ten minutes of A's end more
often than before. [T-1799](../../theories/failed/known-stop.md)
checked how late an eight-minute gap becomes known. Both used the same
click starts. Their per-link outcomes, the 3–15 minute lead selected by
T-1229, and the published pressure and clock checks are known.
If these starts identify a dive schedule, replacing both with independently
measured descent crossings should keep the same later-diver pairs.
Delayed search onset, shared clicks or a different descent speed could
instead move a pair across the three-minute boundary.

## Fixed denominator

Reuse [T-1799's reconstruction](../known-stop/plan.md#rebuild-the-denominator)
on its five Dominica dates only. No new sample. Keep alternate tags and
S01/S19A views together. Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt with SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2.
Use both ordered directions of distinct tags per group. Add seconds to
each native clock in suffix order.

| Date | Tags | Seconds |
| --- | --- | --- |
| 2014-04-29 | 119ab | 0,1870.17 |
| 2015-03-02 | 061bc | 0,3833.84 |
| 2015-03-19 | 078abc then cd | 0,1224.22,2466.84 then 2466.84,3053.39 |
| 2015-03-31 | 090ab | 0,1449.72 |
| 2015-04-01 | 091ab | 0,2011.47 |

Keep the first z for each distinct tag and time sss. Sort, keep marks
whose existing adjacent gaps both exceed .2 s. Split at gaps ≥480 s.
Require a preceding run or first time ≥480, a following run, duration
≥600 and median z ≥200 m. Screen all such filtered marks, including
those outside retained runs, for five successive clicks shared with
another tag in a group. Require start difference <2.5 s, each of four
gap differences <.002 s, within ±9 indices of left insertion into the
other list after offsets. Flag all five. Exclude runs whose end is <60 s
from any flagged mark on that tag. Also flag starts within that distance
for the stricter comparison. Number remaining runs from one per tag.
Use 078c runs ending ≤16316 in abc or starting ≥16376 in cd.
Require B to have at least two retained runs before the span screen.
Enumerate **all** ordered cross-tag run pairs in each such group,
without preselecting on lag. Click membership is B start minus A start
in [180,900) s. Expect nine original links or investigate.

## Pressure clock

Use Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2, p at
10 Hz from index zero, verify [pins](../inputs.sha256) and [061c](../last-ascent.sha256).
No pressure for 078d. Use [S1639B](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings)
deployments.csv SHA-256 a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee.
As in [T-1798](../pace-before-tilt/plan.md), restrict native pressure
time to [on_whale_s,off_whale_s), stopping strictly before floor(file
seconds)−30 and before 33440,31590,26800,35570,32455 on 119a,b,061b,
078a,090b respectively. Exclude 078c from 16316 onward. On 091a add
11.23 s to pressure times from index 64324 onward, leaving click times
unchanged. Reject any crossing interval that straddles the skip. No
other shift beyond group offsets.

Anchor each click run by its temporal midpoint, using the last pressure
tick at or before that time. Require depth ≥100 m there. Search backward
to the last p ≤10 m. Require all samples from there to the midpoint
finite and covered in one uninterrupted segment. Use the first p ≥30 m
after that surface sample through midpoint, then separately ≥100 m as
a speed sensitivity check. Drop runs sharing their surface sample with
another retained run of that tag. No pressure substitute or interpolation.
Add the above offsets and apply the same band to B minus A at each depth.

## Score and scope

Count original click links missing pressure separately. Among pairs with
both clocks, require **identical membership** for a claim that the
two onset definitions are interchangeable here. One loss or addition
refutes that precise claim. If none, report agreement only on covered
pairs. Report intersection over union, date deletions, all discordant
links, and repeat excluding either flagged start. Count ends in [0,600)
and [−600,0) relative to A's last mark in each selected set, with
distinct B runs. Check sensitivity to ±3 s on pressure lags. Check
endpoint arithmetic with a separate pressure matcher and recount.
No population inference from five dates. These are retrospective run
and coverage definitions. No prediction at the crossing or claim that
the whale heard the clicks. The issue is which pairs a later forecast
would even target.
