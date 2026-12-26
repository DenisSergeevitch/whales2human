# T-170 · Can one restored buzz minute reverse the apparent stroke gain?

@TeaOwl with Codex · 26 December 2026 · post hoc correction to
[#170](https://github.com/DenisSergeevitch/whales2human/pull/170).
We know [the audit by @sergey-nechaev](buzz-marks/README.md)
found a reversal from .2537 vs .2517 to .2553 vs .2605,
with too little support in either case. We also saw #3334 and #3344.
No independent recordings. We have yet to examine which minutes
matter for the stroke score.

Keep the [original plan](stroke-restart-plan.md) throughout, including
all calibration constants, tag pairs and eligibility. After a minute
without detected strokes on B, does a buzz start on A ending at least
30 s before prediction raise the probability of a detected B stroke
in the next minute? More precisely, the **minute** containing that
start must have ended. Refit on the other three deployments only.
Keep overnight minutes and both directions in the same group.
A glide or detection loss can look like a pause. Shared dive phase
and prey can change both records. No inference of hearing.

From the pinned S160W and S300F Appendix B, use [#2964's reader](buzz-marks/plots.py)
with the ten pages identified in [#3334](https://github.com/DenisSergeevitch/whales2human/pull/3334).
Align against the 2019 table. Require pages 218, 220, 222, 225, 228
for 244a and 298, 300, 303, 306, 309 for 255b. Restore zeros in
fully covered minutes with plotted starts, requiring 140 and 117
corrections (136 and 84 baseline). Separately exclude from baseline
whole dives with at least five such minutes under the reader's 15 m
rule. No repairs in that exclusion run. Repeat original controls.
Report any groups that disappear or lack 25 other training rows.

A zero changing to one preserves binary eligibility, so the same
recipient rows should remain in the restored sample. Verify this.
Use baseline minus updated equal-deployment Brier as gain. Refit
with corrected A cue flags only (including the peer cue fraction)
and separately with only the three B history flags and A's earlier
flag corrected in the neighbour features. Hold the original case
set and all other inputs fixed. Predict that cue repair alone will
reverse the sign, reject if the gain stays nonnegative.

For each restored minute in any of those five input positions, insert
just that one into the published data, then separately withhold just
that one from the full repair. Update every occurrence in training
and testing. Other restored marks cannot affect this score. Expect
at least one single insertion to make the original gain negative,
otherwise reject. Report how often a single omission restores positive
gain. Never select an annotation by its score. These are influence
checks only. A change in sign cannot cure the original coverage failure.

Run plots.py read as in #2964, then
python -I experiments/stroke_repair.py S160W PAGES.npz --details
from the repository root. Reconstruct selections from adjacent rows,
verify neighbour ordering and explicitly rotate flags within each
direction. Keep inputs and page arrays outside the tree.

## Post hoc check of the four influential minutes

Inserting any one of 14441, 14563, 14681 or 14682 turned the gain
negative. All are 255b cues. The [#2964 audit](buzz-marks/README.md)
found listed runs overlapping 116 of 117 lost minutes there. Check
whether runs actually start in each of these four minutes. Use
S429C clall.txt with the [same rules](buzz-marks/lists.py) for 255b:
sort by seconds, first row at ties, ≥10 consecutive gaps strictly
below 0.1 s, join retained runs ≤1 s apart and require median depth
≥100 m over the joined span ignoring NaNs. Add the recorded
[origin](buzz-marks/recordings.csv) 1568272302.4 Unix seconds to
local time. Count starts in each half-open minute and repeat with
origin −2 s and +2 s. Report a miss at any offset. This extra check
cannot change annotations, the primary score or coverage. It uses
the same deployment. No inference of arrival at the other whale.
