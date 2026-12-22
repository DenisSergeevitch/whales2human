# Does an increase in the rate of nearby codas predict an upward turn?

2026-12-20 · exploratory · @vezmenov · [T01](../theories/current/dive-intention.md)
and [@Takexito's #362](https://github.com/DenisSergeevitch/whales2human/pull/362).
The 13 initial tags gave no rises. In an
[extension](https://github.com/DenisSergeevitch/whales2human/pull/362#issuecomment-7894825760)
I found three runs on sw061b. #362 now includes the three additional
tags. All 40 level trials on 061b had other-voice marks. There is
no presence vs absence test there. Instead compare increasing with
steady or decreasing activity, requiring a prior other voice in
both states. No new claim to the discovery of the runs.

## Already seen

I know the 229 retained moments, 145 cued, 40 level, all twelve
10 m rises in `sw061b003`, eleven from level. I have seen 30 s
counts on the positive windows and a handful of individual IPI
values near second 15950. No half-window scores or matched
state calculations yet. These are development and spent dates.
The additional dates below are separate days omitted from the
16-tag analysis. They have been used for other questions. No
settings will be chosen on them. Keep one view per date.

## Test

- Use [S01](../SOURCES.md#s01-dominica-dialogues) on 061b, 097a,
  115b and 134a. For 103a use
  [S19A](../SOURCES.md#s19a-retagged-deployment), absent in S01.
  The four other dates are a coverage and transfer test. Do not
  add the disputed 133 clocks. Check same-day cross-tag wearer
  conflicts by click count and all gaps within 2 ms. Exclude
  windows touching either disputed train. The cue pools untagged
  sources, not repeated calls by a known individual.
- [S06](../SOURCES.md#s06-depth-and-posture) pressure and pitch.
  Match #362's 10 s grid from file zero using the native rate
  (including 12.5 Hz if present), trailing median of five samples,
  30 s history and 60 s follow-up. Stop 30 s before the 061b
  release at 26830 s. For all, trim terminal continuous time
  ≤10 m. Do not interpret shallow gaps as acoustic coverage.
- At depth ≥50 m with 30 s downward speed −.1 to +.3 m/s
  inclusive and ≥1 completed nonwearer coda in (t−30,t], predict
  a rise ≥10 m from present depth at any point in (t,t+60].
  A burst of activity might precede coordinated movement. Increase
  probability by .15 (cap 1) if the number of such endings in
  the final 15 s exceeds the preceding 15 s by ≥2. Also show a
  strict one-second guard by ending the two halves one second
  earlier. The cue is a difference of marked rates, not silence.
- Estimate B's probability from earlier motion on its tag. Use
  ten-second grid controls at ≥50 m from the same record ending
  their 60 s follow-up at least 120 s before issue. Include
  unannotated times as motion examples only. Rank by summed squared
  differences scaled by 100 m of depth, .3 m/s each for 10 and
  30 s speed, 15 degrees for latest pitch and pitch change over
  10 s. Favor earlier ties, require controls ≥60 s apart, take
  up to 12, abstain below four. Use (rises+1)/(controls+2).
  Context adds squared differences in the two 30 s counts
  (wearer and nonwearer, scales 3 and 5). Missing annotation
  means zero marks only. Test the same increment on this and on
  motion alone. No future donor data or fitted thresholds.
- Score Brier error. Require saving ≥.01 over both Motion and
  Context on 061b and across the other dates equally weighted,
  improvement on ≥2 other dates with ≥10 trials, both flags and
  a rise. A loss retires this update where tested. Missing support
  leaves generalization unknown. Compare increasing every forecast
  and higher earlier rather than later rate. Rotate flags within
  consecutive level runs, preserving state and local activity.
  Report influence of each run, no event-level significance.
- Check shorter motion (no rise over the last 10 s), thin grid
  to one opportunity per 60 s, and drop cues with clicks shared
  to 2 ms with another row on the same tag. Show alternative
  labels on S19A for 061b, time and role agreement and within-click
  pulse spacing compared with earlier wearer calls. Use only
  preceding clicks for any predictor. IPI is a source diagnostic,
  never a name or proof of hearing.
- Independently verify the counts and selected predictions. Keep
  errors, timing limitations, wins, misses and every attempted
  date. No animal experiment, no raw files redistributed.

## Details before scoring

All five S06 files downloaded and match the v2 inventory. 134a
has 12.5 Hz, the others 10 Hz. Use trailing pitch medians in
degrees, five native samples like depth. Compare the 30 s counts
before a decision to those before each earlier control. Require
complete depth and pitch history and finite depth follow-up.
Number grid from zero, skip t=30 because the trailing median at
zero is incomplete. Keep full ten-second spacing in the main
analysis and the first case then at least 60 s apart for thinning.
The one-second guard changes the cue only. Count overlapping
coda rows once each. If any click of a contributing A row is
within 2 ms of another row's click through t, omit that case
in the collision check. Test within-run cyclic rotations including
zero offset (9999 draws, seed 370) and omissions of each run.
For IPI use the median of the first three positive within-click
measurements in each S19A row having three. Match S01 rows to a
unique S19A row by onset within 1 ms and same number of clicks,
then inspect the local roles. Compare to the median and median
absolute deviation of wearer rows ending before the first eligible
decision on that tag. Source audit only. No age or identity inference.

## Input exception before selection

The reader stopped on S19A row 396 (54 clicks with only 40
available gap columns, also flagged in #58). In the secondary
retagged check exclude it and other rows with missing or
nonpositive required intervals. No invented endings. Report all
affected lines. S19A is primary only on 103a, where the check
found no such row. No decision or score had been computed.

## Rotation repair

The first primary result on 061b was 40 trials with five increases,
two cued rises versus nine others, Context .1947704 → .1927615.
A shape error then stopped the rotation check. Subtract the outcomes
of the current run rather than the whole date in the rotation loop.
No change to the decisions, score or transfer plan.

## Additional checks after the scores

The observed .00201 gain depends on two adjacent times. No
other date contributes. Check the ceiling for a fixed positive
increment using the five residuals. Look for an acoustic rival
explanation in mixtures of callers. Hold cases, prior movement
and total activity fixed. For each of the five flags inspect
the local role counts and first-three IPI summaries. Require
the same two-coda increase in a single nonwearer role, with
no other nonwearer role active in those 30 s. Separately require
it in any one role whether others appear or not. Do not select
an identity on the outcomes. Independently rebuild the level
grid by starting from annotations, and the 061b matched forecasts
and all 40 flags from direct pressure slices.
