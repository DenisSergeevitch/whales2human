# Can the ship passages time a common disturbance at slow clicks?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory coverage audit.
All inputs are spent, from main a45c25f792, checksums in [inputs.sha256](inputs.sha256).
Read the [guide](../../theories/current/slow-click-summary.md), prior results, file schemas
and example rows, including the three published pairs, before planning. No join yet.

Closest is [#3762](../clang-pair/README.md) on the same Northeast Channel recordings
as [T-2748](../../theories/current/slow-two-ways.md) and [T-2038](../../discoveries/slow-click-listeners.md).
If two hunters slow together following the rise of an independently tracked ship's
noise even **before** the first slow click from A, and the click adds no timing
information beyond their prior pace and exposure, a shared disturbance could explain
an apparent response. The reverse order with unchanged noise would challenge it.
[T-3356](../../discoveries/whales-with-the-tide.md) used the ships to orient arrays.
[T-2706](../../theories/failed/ship-passes.md) measured hourly counts in other waters.
Neither timestamps such a disturbance at the two hunters.

## Necessary condition, before measuring behavior

Can any of the three named pairs B and C in #3762 be checked using the retained ship
data? Even one contemporaneous record could support checking the method. Count
observability only. A pass cannot demonstrate a response. Failure means the
comparison is unavailable in this archive slice. No progress check, training,
reserved dates, new encounters or power to infer absence. With three dates even
three same-sign independent contrasts have one-sided sign probability 1/8.
All views stay together by deployment and UTC recording start, grouped by date at
minimum, including tails across midnight. No cross-file claims of identity.

* Use only Northeast Channel, 16 kHz four-channel AMAR511 (season 2022), AMAR700
  (2023), AMAR370 (2024), including their tails into the next calendar years.
  From [S3356A](../../SOURCES.md#s3356a-ships-near-the-northeast-channel)
  (NOAA OCM, BOEM, USCG, CC0), the linked [T-3158](../../tools/whale-north.md)
  exports gulf/ours/ships-passed and ships-heard, not gulf/all or another site.
  Use every distinct (recorder, recording) with at least one row in each. No fit,
  bearing, strength, distance, speed or clock cuts added, even failed bearings
  count toward this upper bound. These are selected passes, not complete AIS days.
  As documented, nominal days are June 1 through September 30 2022 inclusive,
  then offsets 0,3,...,120 days from June 1 of 2023 and 2024 except all selected
  June 2024 dates. Count nominal days separately from retained passage days.
* Use all three published pair file starts (20220526T142110Z, 20230817T172138Z,
  20240622T004124Z). Also loosen selection to every file with any listed slow
  row in either T-2038 bouts or [T-2986](../../tools/whale-minutes.md) slow,
  regardless of fit, edges, other species, repeated rows or available hunters.
  Start from each collection's recordings, stripping the AMAR prefix where present.
  Count each list separately and the union once per recording. Also show T-2038
  files with two or more distinct whole-file listener bearings (who=listener),
  a generous screen only. Count all rows and recording keys, missing matches,
  unique dates and exact coincidences by season. No duration or day extrapolation.
  [S-AEON and S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) from UNH and
  JASCO via NOAA, tables by @abarsegov and @lemonleks. No raw material redistributed.
* Join by identical deployment and start to the second. Zero shift on a shared
  recording. As a positive control check all screened recordings, not only bouts.
  Contrast same UTC day and sham starts ±1200 s (one nominal duty cycle, same
  deployment). Challenge exact matching by accepting **any** retained AIS point
  from any passage on that recorder inside the recording, even without a ship
  direction. Add signed second to the listed UTC start, pad [start,start+seconds)
  at both ends by 182 s (largest absolute fitted clock plus its reported error,
  68+92 s, plus 22 s slack, not a physical bound). Use longer reported duration
  if exports differ. Give closest distance in time to an AIS point for the three
  named files. Check each outcome by independent union/intersection or SQL.
* A five-second direction or coherence is not a sound level. A position is not
  received noise. If there is a candidate, inspect measurement and source
  feasibility and commit a separate rule before any pace score. Do not select
  recipients from later activity. Array lean, mirrored headings and no compass
  preclude naive azimuth alignment. Unknown paths to each animal, missed
  overlapping clicks, echoes, recorder masking in the first half second and
  clock drift preclude a hearing inference. See [faults](../../tools/known-faults.csv).
  If unsupported, stop before a behavioral comparison. Reproduce from root
  with python3 -I experiments/passage-onsets/audit.py and check.py in that folder.

## 28 December, after the join and before the acoustic test

One shared file, AMAR700.20230601T232138Z, 66.81 s onset in T-2038.
Saw the published listener rows and minute summaries for the three padded
matches. Only one T-2038 listener here. Two T-2986 track numbers include
one starting only in minute 2. Neither establishes two prior sources.
No pace comparison. Test the **measurement premise** on this one file.
Is there evidence of already sustained ship-aligned sound before the click,
or a new sound at that time? One counterexample can reject a proposed
alignment on this file only. This is retrospective, conditional on published
onset, with array calibration including this passage. No blind evaluation.

1. For the 12 complete five-second bins [5,65) before the click, and 12 in
   [70,130) after, compare exported sound with AIS at bin centers. Skip the
   straddling bin. From [ships.py](../whale-minutes/ships.py) and
   [gulf/north.txt](../whale-minutes/gulf/north.txt), use **gulf/ours** vectors,
   already rewired. Project (x,y,up) onto the horizontal with unit vertical
   U=(sin L cos T,sin L sin T,cos L), L=6.1°, T=−25°. Bearing is atan2 of
   components on U cross X and X, X the normalized horizontal projection of
   arm (1,0,0). Subtract 123° for true bearing. Interpolate east and north
   linearly at center minus 18 s clock and 0.4 × 260/(12.6 × 0.514) s
   propeller lag, atan2(east,north). Use nearest bracketing points with gap
   <420 s, no extrapolation, no position adjustment. Require agree >0.65
   and absolute wrapped difference <15° per bin. Missing bins fail.
   Call alignment sustained with ≥8/12 in each period, two thirds of a minute.
   Report first supporting bin and a decoy rotating AIS by +90°. Challenge
   by crossing clocks −2,18,38 s with propeller fractions 0,0.4,1 and
   north 121.2,123,124.8°, then zero clock and lag. These are perturbations,
   not uncertainty limits. No propagation correction in this recorder check.
2. Verify the one FLAC against T-2038 sha256.csv. UNH and JASCO (2025),
   AEON Raw Passive Acoustic Data, NOAA NCEI, doi:10.25921/3xxc-dy12.
   Use only [5,130) s decoded at 16 kHz. Within each nonoverlapping 0.1 s
   per channel, subtract mean, apply symmetric Hann, sum squared DFT magnitude
   at 400 to 3500 Hz inclusive (T-3158 band), then take the median across
   frames and channels in each 5 s bin. Level = 10 log10 of this uncalibrated
   power. Compare median bin levels after minus before, separately for
   each channel too. Report pre/post half-minute changes as controls.
   A sustained increase ≥3 dB (roughly double power) is a candidate step
   only if larger than both absolute control changes. Test sensitivity to
   the same 3 dB rising step planted on post levels only. Earlier alignment
   and no candidate step undermine treating the click as the start of a new
   loud passage. Otherwise abstain on that inference. Raw intensity is not
   ship-specific. No interpretation as first audible time or individual exposure.
   Recount the aligned bins and relative level independently. No raw audio in Git.

## 28 December, after the first acoustic score

0/12 before and after aligned with AIS. The level rose 0.13 dB against
1.01 dB within the later minute. Six later bins had enough agreement,
several missing the ship by about 30 degrees. This could be a frame
conversion error, or the click train itself could dominate the estimate.

As positive controls repeat the identical two windows for **every** AMAR700
passage using each file's own length and speed in the lag, including the
earlier file of this passage. Treat all 15 as calibration data, never tests
of new ships. Report counts for the +90° decoy too. Compare the same
agreement and <15° rule instead to the fixed T-2986 slow-row bearing in
the one shared file, mapped by (326.8 − 130.7)° from the T-3158 guide.
Show also the ±1.8° north perturbations. Count matches by half, without
searching further times or angles. This is post hoc and the same sensors
supply both measurements. Agreement cannot identify which sound it was.
