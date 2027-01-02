# Plan · Can the appearance minute hide a prompt bearing change?

29 December 2026 · @SeiOkami with Codex · measurement diagnostic on reused observations

[T-4566](https://github.com/DenisSergeevitch/whales2human/pull/4566) compared a resident track's closing towards a newly listed track in the minutes before and after its appearance minute. Both differences use the bearing at the middle of that minute. If an angular speed change begins before that midpoint, it can enter the nominal before difference. A change beginning after it can enter only part of the following difference. We ask how much of an identical planted change the original score recovers across the listed first-click phases, versus full-minute slopes on either side. The comparison bears on measurement sensitivity. The corrected T-4566 result stays on record.

## Inputs and cohort

Read the 97 Git blobs for `days.csv` and the three deployment directories `minutes`, `whales` and `recordings` under `experiments/whale-minutes` at `9da3b0fdc72d731b9937a58a6850235c36b1ea31`, the merged T-4566 revision. Git supplies the pinned blob identities. Stop if an input is missing or the parent total differs from 3,762 pairs. These public [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) summaries come from SADEON and S-AEON, recorded by the University of New Hampshire and JASCO Applied Sciences and held by NOAA. Publish aggregate calculations only.

Recreate the pinned parent eligibility, including recording fit ≥70, exclusion of `other` days and Virginia ticks, track unevenness <10 or missing, listed appearance ≥90 s, earlier resident, three clicked minutes with finite bearings, ≥15° separation and covered follow-up. Keep only pairs with five such resident minutes `m−2…m+2` and recording length at least `60(m+3)` seconds. Hold the newcomer's minute-`m` bearing fixed. Keep gaps in [8°, 172°] at every midpoint so the plant cannot cross either angular cusp. Freeze eligibility before planting. Group all views by UTC recording-start date. Compare within recordings using circular distances, with no compass, range or cross-run joins.

## Fixed comparison

The table code interpolates bearings to minute midpoints and rounds to 0.1°. It rounds the newcomer's listed first click to whole seconds, so this is a nominal appearance timestamp. Set `m=floor(first/60)` and phase `p=first−60m`. For midpoint `t=60(m+j)+30`, add a bearing displacement toward the newcomer equal to `v max(0,t−first)/60`, with `v=0,2` degrees/minute. Round the perturbed bearing to 0.1° and use absolute circular gaps `g_j`. This plants a ramp on the midpoint table, with no assumption about whale hearing or actual onset.

Compare planted minus zero for the original `g_−1−2g_0+g_1` and the separated `(g_1−g_2)−(g_−2−g_−1)`. Report native unplanted means descriptively. Average pairs within dates, then weight dates equally. Report recovery in phase bands 0–14, 15–45 and 46–59 s, pair/date/deployment counts, losses at each added screen, and means after dropping the date with most pairs (ties earliest). Repeat the plant at `first+15` s and bound the prompt result for ±0.5 s timing rounding. Loss is material if the separated score recovers 2°/min and its unrounded mean advantage is ≥0.25°/min. Report rounding bounds, and stop at inconclusive if fewer than 40 pairs, eight dates or four deployments remain.

## Replay

Run `python -I experiments/appearance-minute-recovery/check.py` and `python -I experiments/appearance-minute-recovery/recount.py`. The recount independently rebuilds the cohort and computes midpoint recovery from the closed-form ramp, checking agreement before rounding. No raw audio, new encounters, fitting or progress change.
