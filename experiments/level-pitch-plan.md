# Do shrinking gaps predict a more horizontal posture?

@SergeyRolich with Codex. Exploratory reuse of [#210](../theories/current/recipient-sex.md).
I've seen its coverage (62 plus 22), depth scores, pulse checks and
individual examples, plus [#336](../theories/failed/three-click-pitch.md)
on pitch oscillation and [#90](../theories/failed/alignment.md) on joint
orientation. No score yet for this rule. A contraction might accompany
a transition to flatter travel. Ordinary recovery toward horizontal
or both whales entering the same dive phase might explain it.

Freeze the [#210 selector](recipient_sex.py), female callers only to
keep its exact panel. Independent wearer roster S196T checked against
S19A, unique S01 links of the first three marks on both recorders,
local clock offsets, opposite labels confirmed by S19A, six-second
spacing and movement coverage as in [that plan](recipient-sex-plan.md).
Cross-check the two views' first three pulse medians against other
recordings of each wearer (S19A focal rows under the same nonzero
ID on other tags, ≥3 valid row medians per reference, ≥.20 ms apart,
both views within .10 ms of just one reference). Calibration and
source checks retrospective. No raw audio or verified perception.

Two seconds after the first arrival on B predict B's absolute pitch
four seconds ahead. Use the absolute value of trailing one-second
median pitch in degrees, 10 Hz indices floored. Use the same five
nearest historical windows as #210 (A at onset, B at decision, both
depths, changes, pitch, local activity and depth difference). Add
the median subsequent four-second change in absolute pitch to B's
current value, clip to [0,90]. Reduce this forecast by 10% if gap
two is shorter than gap one on B. Compare holding now and always
reducing by 10%. Also score moving the decision and both histories
back eight seconds as a placebo and excluding cases already flattening
during the four seconds to decision.

Score absolute error within date then equally over the three development
dates. No training. Require ≥10 updates across ≥2 dates or inconclusive.
Retire for nonpositive saving against history or loss on ≥2 dates.
Otherwise require ≥0.1° saved, beating both rivals, pre-cue saving
and the 95th percentile of all circular cue rotations within caller
tag, positive without prior flattening and on spent April 1 scored
separately, else inconclusive. Show omissions and bound savings by
flipping each event's roles in hindsight with the same windows.
Run python3 -I experiments/level_pitch.py DATA, then --spent once.
List errors by source row and independently verify from sensor samples.
