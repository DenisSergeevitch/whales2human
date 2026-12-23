# Does a run of adult-like clicks warn of a calf's ascent?

@Waland2 with OpenAI Codex · exploratory · first plan before scoring

[Tønnesen et al.](../SOURCES.md#s-t18-tag-wearers) describe loud adult
echolocation just before presumed first-year calf A (Aurora) ascended
on four deep dives on 24 April 2016. Can a rule that waits for evidence
of an older animal actually forecast a rise **in the next minute**, or
is the calf already rising or still busy at depth? This is a test of
one age pairing. It cannot estimate how a calf differs from an adult
recipient. [F02](../theories/failed/descent-command.md) motivates the
prior movement check. [#238](https://github.com/DenisSergeevitch/whales2human/pull/238)
looked at coda tempo on other young tags. Here use echolocation and
within-click spacing on a different calf.

I have seen the paper, including the four selected profiles, click
plots and authors' interpretation, related PRs, figure structure and
[S06](../SOURCES.md#s06-depth-and-posture) file inventories, depth ranges
and counts of deep episodes (four on 115a, one on 115b). No paired
forecast scores yet. This is one previously studied day, also spent
under [F04](README.md#which-recordings-count). No fitting, tuning,
holdout or independent replication.

## Freeze

1. Take all four dives I–IV in Fig. 3. Assign the recipient from
   Table 1. The caller is a putative nearby adult, potentially several.
   Use the first **five consecutive plotted pulse intervals above 2 ms
   within 10 s** in each of e–h. Decide at the fifth mark. The threshold
   follows the paper, the run aims to reject stray high readings during
   calf trains. Use only marks through decision, no interpolation of
   missing labels from later clicks. Audit the angle and level panels,
   the authors' blue assignments and near-threshold marks. No inference
   of silence, direct path, parentage, intent or reception.
2. Read vector coordinates from the [paper](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/09/tonnesen-et-al-2018.pdf),
   SHA-256 `01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf`.
   Use seconds on the magnified panels, zero at the start of the
   highlighted click series on the corresponding a–d minute axis.
   Verify the scale and join with the far end, colour transitions and
   Fig. 1c. Use linearly interpolated black depth profiles a–d.
   Guard against drawing and clock error by moving decisions ±15 s.
   Check against independent extraction and raw S06 v2 pressure and
   pitch if a trace can be identified by the full dive pattern.
   Never align to forecast skill. Flag clock conflicts, do not silently
   choose a more favourable time.
3. For each first warning with 60 s history and 60 s follow-up within
   the profile, predict metres risen over the next 60 s, positive up.
   Abstain and explain on missing coverage, no qualifying run or
   unreadable axes. Continue the average of the prior 15 and 60 s
   vertical speeds for one minute. With the cue add 15 m (a sustained
   extra 0.25 m/s). Compare also holding depth and continuing just the
   last 15 s. The dive, calf, depth and recent motion are the same for
   both forecasts. This conditional test gives no false alarm rate in
   unplotted water. Shared dive phase and proximity could explain any
   gain. No prey or adult motion observed.
4. Report both errors, wins, misses and mean absolute error (MAE) per
   warning, equal dives. Repeat the same update **120 s earlier**
   in each dive as a timing decoy. List leave-one-dive-out gains.
   Separately count rises ≥30 m, flag those already rising ≥10 m in
   the preceding 30 s and repeat without these. A forecast of ongoing
   motion is weak evidence for a new ascent.
5. Require ≥3 eligible dives. Nonpositive MAE saving or losses on
   a majority retire this update here. A promising result needs ≥5 m
   saved, positive savings deleting any dive and shifting either way,
   better than both simple alternatives and greater saving than at
   the earlier decoys, plus two hits without an underway flag. Otherwise
   inconclusive. Unresolved clock or source ambiguity limits the verdict
   to the plotted associations. Four dives from one recording give no
   population uncertainty estimate.

Run `python3 -I experiments/calf_ascent.py "$D/calf.pdf"` from the root.
Print every decision with the cue and motion times, actual rise, forecasts,
errors and exclusions. Independently reconstruct the decisive cases.
If this fails, distinguish an excessively large adjustment from an
incorrectly timed one. A new biological test needs separate tagged
calves with continuous, independently assigned arrivals and motion.

## Before computing the movement scores

The IPI plots have two tied x positions in dive III. Preserve paint
order, use marker centres, round pulse spacings to .001 ms and check
±.01 ms. I inspected counts, the first few spacings, first qualifying
indices and trace geometry. There is an early run in III during the
red portion of the dive. Keep it, also show the first blue start for
each dive as a retrospective assignment check. Calibrate from the
printed ticks. Flatten cubic segments before linear interpolation.
As interpolating at the warning can use the next vertex, repeat with
the last available vertex as the present depth. Check the tag at
or before each sample time as a stricter alternative.

Use the Fig. 1c clock at the first coloured point for each dive plus
the same within-panel seconds. On the 115a candidate check zero offset
and derive a single correction from the first descent alone (least
median absolute depth discrepancy, accounting for a constant vertical
bias, first 600 s from the first 50 m descent, integer offsets within
±180 s). Check all six deep excursions against the other tag and
against the printed trace. Check ±15 s, prior tilt and the agreement
of the two figure clocks before interpreting an onset. S06 v2 pressure
and pitch only, no additional encounters.

## After scoring the four profiles (80b3970)

Plot MAE 33.442 to 29.223 m, three improvements but hold gave 13.805
and no rise reached 30 m. The last-vertex version lost. Nominal saving
is below 5 m and above zero. The planned result is inconclusive.
The first Fig. 1c alignment preview (using raw path endpoints) favored
115a near +12 s. I checked angle and level at the 20 marks. The alarm
in III is during a predominantly calf stretch and II spans a gap of
about 7 s.

Keep this verdict. Before scoring aligned sensor motion, add three
exploratory challenges.

- Bound what **any** fixed upward adjustment could have saved in
  hindsight using the median residual, and apply the same +15 m
  change to the stronger hold baseline. Neither is a new test set.
- For clock uncertainty enumerate every integer shift from −15 to
  +15 s. Let each dive even choose its own shift. Count how many
  distinct dives could reach 30 m and how early or late the warnings
  came relative to maximum depth in the final 10 minutes before
  crossing 50 m on return and the last crossing of 100 m.
  These are retrospective landmarks only.
- Distinguish timing from attribution. Check the first qualifying run
  restricted to the authors' blue portion, an explicitly retrospective
  screen, and compare the plotted angle and level at the five marks.
  Keep raw discrepancies. Use no role from the timing of an ascent.

## Before the other two calves

The first sensor run (c2acf19) indexed a one-second overview with
10 Hz indices and stopped. Fixed in c3c2a35. At +12 s, 37.467 to
32.387 vs 14.912 m holding depth. At zero offset the update lost.
Dive I missed 30 m by less than a metre. Check whether even the
hindsight constant beats holding at any of the 31 common offsets.
Inspect pitch direction against pressure changes on the same dives.

The other calves have blue marks in Fig. 1a,b but no Fig. 3 IPI panels.
I have seen their profiles and path extents. Before computing their
forecast errors, freeze a limited check of the **blue onset** comparison
above on both, using A's coarser Fig. 1c for calibration. Take the first
blue segment starting below 50 m per continuous >50 m excursion.
Require 60 s of plotted history and follow-up, use the full black
profile, same +15 m, earlier decoy and ±15 s. Report every selection,
truncation and the three calves separately. These are other encounters
for an exploratory label check only. Do not substitute them for the
four original warnings or call the published labels real-time cues.

## Final robustness checks after eebef33

The two additional profiles gave four blue starts and no ≥30 m rises.
The tag's best common upward increment lost to holding depth at each
of 31 offsets, by at least .438 m. The chart had exceptions. Extend
the tag comparison to every 0.1 s sample between the limits. Compare
warning times with taking five marks regardless of spacing inside each
click and with five below 2 ms. Count abstentions and keep the 10 s
limit. These are age-blind and small-source controls, not assignments.
On J alone, check the single 231 s label against 133b using the already
published +2342.5 s clock in [#238](https://github.com/Waland2/whales2human/pull/238).
Verify the profile and compare ±15 s. No S06 file for R. Stop with the
original verdict. The available IPI series cover only A.
