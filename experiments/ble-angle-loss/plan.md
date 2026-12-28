# When does a pair disappear from just one direction list?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory measurement audit

[Closest intervention #3689](https://github.com/DenisSergeevitch/whales2human/pull/3689)
lost 63/196 slow-row credits at 13° in Northeast Channel mixtures (no shared
dates here). On the same Blake Escarpment minutes as [#3326](../../theories/current/ble-missing-middle.md)
and [#3063](../../theories/current/two-track-minutes.md), if two linked hunting
trains survive on the wide view and return on the narrow one when only angular
suppression is removed, an apparent loss of company can arise after detection.
This tests listing, not slow rows or single-click collisions. #3326 required
≥20° both sides, #3063 primarily ≥15°. [#1877](../../theories/failed/bearing-loss.md)
failed to forecast track loss from one view. [#3304](../../theories/current/ble-relative-motion.md)
tested changes in 3D angle. [#3354](https://github.com/DenisSergeevitch/whales2human/pull/3354)
tested impending time collisions. Here the prediction concerns **which view
will lose a series**, holding the minute and linked paths fixed.

Read the [listener guide](../../theories/current/listener-summary.md),
[slow clicks](../../theories/current/slow-click-summary.md), these results,
[#3249](../../theories/current/ble-stable-pairs.md), open work including #3700,
#3719 and #3709, #1062, register, ledger, source methods and schemas. No pair
counts for this rule seen. All dates spent. No fit, holdout or reservation.

## Two views

Reuse [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
via [T-2986](../../tools/whale-minutes.md) and [T-3326](../ble-missing-middle/plan.md).
Use the seven SHA-256 pins there except days.csv at 78ebb7ad31
(9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308).
All 37 rows for the two devices in October and November agree with b9f9718b88.
Use the same recording and mark screens. File stamps 20191028 through
20191116 inclusive, fit ≥70, stamp date not flagged other there (blank or
absent allowed). Subtract 51 s from BLE2018-384 per [T-1600](../id-twoarrays.md),
leave BLE2019-705 unchanged. Each complete 60 s starting at multiples of 60
from 384 file start contained in exactly one retained 705 file by published
duration. Group both by UTC date of corrected minute start, flag midnight.
No partial dates. Expected 570 minutes, Oct 28–31, Nov 1–6 and 8–12, 2019.
Intervals half open. Use nearest even samples (16 kHz), bearings nearest even
tenths of degrees and circular distances. Count all finite-bearing detections
for lists, including unassigned and possible echoes. For reference tracks
require finite loudness too, nonnegative file-local whale, echo false, ≥60
steady and 0.5 ≤ uneven <10 (missing fails). Abort on duplicate within-track
times. Use published corrected local bearings, no compass, speed, range or
depth. Lean at 384, beam, other species, nonrigid paths and masking remain.

For every 384/705 track combination in the minute use [T-3326's clock](../ble-missing-middle/score.py)
on the entire minute. All 705 minus 384 differences strictly within ±2 s,
densest 30 ms window starting at a difference, earliest tie, ≥12 differences
and ≥twice the best count starting >100 ms away (zero if absent).
Greedily match in order within this window, advancing the earlier side
when outside, both on matching. Require ≥12 matches. Retain only links
unique both ways among passing links. Repeat with all 705 times rotated
±20 s modulo 60 and resorted within track as wrong-clock controls.
On each side require a circular mean resultant ≥0.5 over that track's
minute clicks. For every unordered pair of retained links require ≥3
common 10 s bins from minute start each containing ≥1 click from all four
tracks. Take every qualifying pair once. No angle screen for this denominator.

## Predict a missing listing

Rebuild [#3689's list](https://github.com/ormeilu/whales2human/blob/663a6a3e0b65e2dfb70e60cc2de275a26df9338a/experiments/near-train/score.py)
on the detected marks of each minute. Use bearings as supplied (no 90° turn),
all levels and fits within retained files, adapting the input to isolate
listing on the exported marks. Require ≥40 marks. Count marks strictly
within 6° of each integer −180 to 179. While the largest count is ≥30,
choose that centre (smallest signed tie), keep if ≥20 adjacent gaps of
its time-sorted marks are strictly between 0.25 and 1.6 s, then suppress
all centres strictly within 13° even if rejected. Control removes only
suppression of *other* centres. Score a pair listed if two different kept
centres lie respectively <6° from the two reference circular means
(unrounded). A control hit need not be two distinct peaks. Report also the
stricter control requiring both reference tracks individually supply ≥30
of their own marks and ≥20 such gaps inside their respective candidate
cones. This guards against two votes for one broad cloud.

Primary contrasts have separation ≤13° on one view and ≥21° on the other
(list boundary and first loss-free placement of #3689). At minute end
predict fewer paired listings on the close side. Report both, wide only,
close only and neither. Score wide-only minus close-only as a fraction of
contrasts, by date and pooled, both device orientations, range dropping
each contributing date and dropping the busiest file pair (by contrasts,
earliest 384 then 705 stamp breaks ties). Report both-wide (≥21° each)
by device as a hardware check. Also tabulate losses restored by each
control across all views in ≤13°, (13°,21°), ≥21° bins even if no contrast.
One wide-only case restored on the close side by the strict control is
a concrete demonstration. Require ≥5 contrast dates, both orientations,
more contrasts than either rotation, positive gain for both orientations
and every removal and a strict demonstration to suggest a repeatable
deficit. Otherwise inconclusive if support missing or retire the direction
if supported but wrong. Five independent unanimous signs would just reach
1/32 one-sided. Days can share animals, no significance test or biological
power here. If no contrasts give the closest pair by smallest sum of
positive excess above 13° on the smaller and shortfall below 21° on the
larger, ties by time then ascending 384 IDs.

## Did the track itself go missing next?

For contrast pairs only, check the following 10 s if fully covered by
both same files. In turn each link is target B, the other companion A.
Require both B tracks active in the last 2.5 s of the minute. Predict
more wide-only than close-only continuations of B (≥3 screened clicks
with same local ID in those 10 s, minimum for two gaps). Count zero
separately from one or two on the weaker side. Show each case. This is
secondary, descriptive, no extrapolation across file edges. Later marks
enter the track labels themselves. No real-time forecast, alignment at
the source, direct-path proof, response order or identified recipient.
A remaining track does not imply audibility. A missing label cannot show
silence. No Listener check can pass. Recount links and listing independently
on the same tables. Run python3 -I experiments/ble-angle-loss/run.py DIR
with the two Parquets. Keep counterexamples and compare both clocks.
