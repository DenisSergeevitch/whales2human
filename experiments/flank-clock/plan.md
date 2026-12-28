# Does moving the sensor clock change the dip after a call?

27 December 2026 · @ormeilu with Codex · exploratory measurement audit of T-429

[Stillness prediction 1](../../theories/current/stillness.md) and
[#2946](../../theories/failed/wearer-rotation-match.md) share Dominica,
2 March 2015, sw15_061b. A reproducible acceleration peak at the same lag
from isolated low-frequency knocks **outside** all listed codas, beating
displaced knocks, could distinguish a common offset from the apparent
timing of turns around calls. [#2648](../../discoveries/click-imprint.md)
uses search-click trains and [#1820](../../theories/failed/click-edge.md)
reads movement around the calls themselves. Neither supplies this clock.
See the [movement guide](../../theories/current/listener-summary.md).

I saw the published results (including the similar pre-call dip), plans,
scripts, manifest checks and headers before this plan. No reserved data.
One spent date includes 061a/c and all S01 and retagged views whatever the
month spelling. No fitting, split or independent replication. Checked the
[exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and open PRs including #3717 and #3129. This tests neither stereo caller
assignment nor a monthly or cross-tag offset.

## A clock without target clicks

Use [#2946's inputs](../wearer-rotation-match/README.md), verify the
[manifest](../stereo-caller-label.sha256) and its S06 hash there. In S19A
take physical lines 2–219 in first REC appearance order, then numeric Whale
then line, zipped to S07 1204–1422 except 1390. Require 120 kHz stereo
and length within 2.5 samples of (1 + Duration) seconds. Clip zero is
TsTo minus .5 s by that join. Require the whole clip in [60,26678] s
(60 s inside the [estimated wear](../behaviour-labels/deployments.csv)).
No independent recorder origin. Ignore every sw061b interval from TsTo
to TsTo + Duration inclusive padded .10 s either side, all roles and sizes.
Additionally discard clips 52 and 129 by **CSV line**, and extend those
rows' veto a further .5 s on each side for [missed clicks](../../theories/current/ending-sound.md).
The [other-rate fault](../s07-join-audit/README.md) is outside this set.

Search only the first and last .5 s, each in 10 ms nonoverlapping bins
from that flank's beginning. For each centre bin 10 through 39 (zero based)
require its entire 21-bin window clear of the veto. Reject raw clipping
(any absolute sample ≥ .999 full scale there). Demean each bin and channel
separately, use Hann-windowed FFT squared magnitude summed over 100–900 Hz.
This local low band avoids filtering a coda back into its flank. For each
channel require centre power strictly above all 20 neighbors and ≥10 times
their positive median. Require centre power above summed 2–20 kHz power
on each side (reject click-like peaks). Rank by smaller channel ratio
descending, earlier time then lower clip number. Keep only candidates
more than 1 s from every already retained one across overlapping crops.
These are candidate mechanical impulses. Flow, unmarked sounds, echoes,
masking and unknown filter delay prevent identification by spectrum alone.

For each retained bin midpoint t read S06 raw tag-frame A at native 10 Hz,
sample zero at 0. For lag j = −3,…,+3 samples take the norm of the second
difference centred at floor(10t + .5) + j. Positive means later sensor.
Divide by the median of the same statistic at j = −10,…,10 (skip nonfinite
windows or nonpositive median). Repeat the whole read at t ± 17 s
([shift origin](../../discoveries/click-imprint.md)), require all three.
Use equal candidate mean per REC then equal REC mean. Seek a unique
interior maximum exceeding both displaced maxima, with ≥10 candidates in
≥4 RECs, same maximizer on dropping any REC and in both chronological
halves (floor half first). Otherwise abstain. Four blocks allow removal
and two pairs, ten events leave five per half. These are stability screens,
not a confidence interval. Report all curves and attrition. Even success
only gives a candidate alignment to a sample, not documented hardware
latency or a bound on acoustic travel to either animal.

## What changes in a concrete comparison?

Replay [prediction 1](../stillness-plan.md) on this tag. B is the putative
wearer, A any Focal 0.0, B starts 1.0, roles local, no named source.
Use every sw061b row, increasing (TsTo, end, role as in
[heard_call.py](../heard_call.py), nClicks, line, REC), end from first
min(nClicks−1,40) ICIs. No evidence of silence from missing rows.
This retrospective contrast conditions on later annotation and matched
moments. Time zero is the first marked arrival, yet neither role nor call
size is necessarily knowable then. Never infer hearing or response.

Use native samples k = floor(10 TsTo) + j (Python float, same for a
control at its own time), j as above. Cut before 26678 s, exclude first
60 s from all movement windows including controls. Use p and the full
published angle triplet together only for exact parent arithmetic,
never mix repaired axes ([posture audit](../posture-audit/README.md)).
Also check the angle on the original sets using orthonormal columns
unit(A), unit(A × M), their cross product, from tag axes unaffected by
posture drift. Reject invalid frames. For either rotation take shortest
3D angle in degrees between endpoints divided by seconds, then log(1 + rate).
Prior five is mean over five adjacent 1 s intervals ending at k.
Way is sign of trailing 5 s depth speed, zero for absolute speed ≤.3 m/s.

At each shift rebuild the spent calls of [heard call](../heard-call-plan.md)
with [its selector](../heard_call.py). Outside starts ≥3 clicks, no
earlier row ending at or after −3 s, no wearer start in [0,8], finite
p, angles and A throughout [−13,8] s, strictly >13 s from last accepted
start. Reserve all such starts. In eight rounds give each one the next
available moment at 13…600 whole seconds distance (earlier first), same
coverage, ≥13−1e−6 s from all reservations including previously taken
controls, no row intersecting [−3,8], same way and depth difference
≤max(5 m, .25 × call depth). Spent starts need ≥2 controls.

Then take outside starts ≥3 clicks at least 13 s from spent starts,
no wearer start in [0,4], ≥4 s after last kept. Try ±5…60 s nearest
first, earlier first, no outside start within 2 s inclusive or wearer
start in [0,4]. Both sides require [−6,8] s coverage, finite prior five
and 2 s rotation ending at 0,2,4,6,8 s. Same depth tolerance and way,
prior five and prior 2 s rotation each within .3. Keep up to eight
controls at least 20 ticks apart within set, require three. Use
[stillness.py](../stillness.py) with movement shifted under fixed marks.

Primary audit holds zero-shift sets fixed and moves **all** rotation
windows. Compare 2–4 s rotation minus prior five, share of controls
outranked (half ties), average over calls. Predict <50% throughout
and also lower plain rotation rank after than at −4…−2 s throughout.
A reversal defeats robustness. Report each shift, ties and changes
of side of .5 vs zero by call, also rematch from scratch to separate
selection from measurement. Show REC omissions and tag-frame sensitivity.
Exclude any fixed set lacking valid endpoints for the whole grid.
Independently recompute the fixed-set score using rotation matrices.
Run python3 -I experiments/flank-clock/check.py D on that layout.

## What could this study detect?

A single tick shifting the sign of a descriptive comparison can be
demonstrated exactly. ±.3 s spans the guard of #1820, a stress test,
not a measured error range. One date gives minimum one-sided sign
probability 1/2, removal leaves zero. No power to exclude a response,
no population inference or Listener check. Without external timing
anchors do not choose a correction from the movement result.
