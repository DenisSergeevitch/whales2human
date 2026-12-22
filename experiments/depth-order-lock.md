# T01 · Development record and lock for 12 April 2016

2026-12-22 · @venglov with OpenAI Codex

[Plan](depth-order-plan.md) in `9c448d05`, [scorer](depth_order.py) in
`40fccaf4`, based on upstream `835e9528`. The branch was created locally.
The GitHub connector verified the account but could not create the missing
fork. No draft was available when the plan was recorded.

The first development run gave 349 cases, 136 helped and 213 hurt.
MSE in m² was 0.16854629 repeating the preceding change, 0.15410162
for history with sorted gaps and 0.15458470 with order (−0.3135% gain).
The fitted slope on all seven dates was positive at +0.02364035 m per SD.
Each of six wearer groups cleared support. The sign tail was 43/64,
the rotation tail 270/1000 including the observation. Removing the
busiest date gave −0.9399%. The pre-arrival gain was −0.4016%.
Even the best single nonnegative scaling of these held-out corrections
was zero. **Development failed.** Keep the same scorer and all criteria
for the reserved date. Do not select another rule on these recordings.

After seeing development, add one diagnostic confined to those seven
dates. The no-lookalike check lost 61 forecasts. A matching prefix
can instead help locate a sender. Follow the [#336 audit](three-click-pitch-plan.md)
on S19A. For each primary and secondary tag pair on the same day,
compare valid four-gap prefixes (each gap positive and within 2 ms
of its counterpart). Count offsets to the nearest second. Require a
unique modal bin with at least five links. Compare its size with the
20 bins displaced by one to ten seconds on either side. Require a unique
link in both directions across accepted bins and a partner marked focal
(role 1, nonzero IDN), with the same gap bounds and competing-mark
screen on its recorder. List the qualifying row pairs and compare the
original forecasts, without refitting. This retrospective attribution
check cannot change the verdict. The offset mixes clock and path delays.

For independent verification reselect the decisions from decimal source
times, recalculate the endpoint and training features, and solve by
augmented least squares. Check all primary forecasts and the optimum
scaling from the paired errors. This is a second calculation on the same
data by the same agent.

## Result after the lock

The first evaluation of 103a with scorer `40fccaf4` after lock `1fce31b7`
gave 22 cases, q SD 0.03724 and 4 helped versus 18 hurt. MSE went
from 0.21796528 to 0.22921920 m². This date is now used for the rule.
The second implementation in `02a9e766` reproduced all 371 forecasts and
found 15 paired candidates, .09316 → .09460 m². Counting direction
switches and omitting five-minute blocks on 103a were post hoc.

After loss of the temporary checkout, the four local commits were
restored from the session record and verified against their recorded
Git IDs. These files were replayed unchanged on a newer main.
The [recording and clock checks](depth-order-audit.md) followed the
updated project guidance after scoring. Neither these checks nor the
replay changed the model, thresholds or verdict. See the
[report](../theories/failed/depth-order.md).
