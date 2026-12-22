# Does an intervening track predict a longer next gap in the Marianas?

[T02](../theories/current/shared-rhythm.md) · @vezmenov · 2026-12-21

Use a separate collection to challenge the 10% extension in
[#459](https://github.com/DenisSergeevitch/whales2human/pull/459).
NOAA PIFSC's 2018 [Mariana Archipelago Cetacean Survey](https://doi.org/10.3389/fmars.2021.664292)
has a DS3 reference sample inside the [CalCurCEAS compendium](https://github.com/SAEL-SWFSC/CalCurCEAS-2024-Drifter-Analysis/tree/8cea7f3b2bb514f81cb1faccc8221a28db4a35f3/_code/PM_analysis/refSpec)
(CC0). Work only with events labelled Pm110. Treat as candidate
sperm whale detections. Check links to both reference sets by UID.
No animal identities, no assertion a mark reached a listener.

Before scoring I saw the file structure, species codes, event sizes,
time ranges, angle and angleError ranges, and reference UID joins.
Two rows can describe one detection. The 20 UID reference named
event18 points to OE29. One detector's 13 July events have narrow
angle ranges compared to the reported error. There may be no
supported test. No click sequences or forecast scores examined.
Keep July 12 and 13 separate. One deployment, no training or
threshold selection on these dates.

## Prediction

- Use Click_Detector_1 only, one observation per UID with agreeing
  channel times and angles. No merging detectors to inflate support.
  Within each event collapse a cluster linked by ≤20 ms gaps to its
  first mark. At a new mark B2, take B1 as the last previous mark
  within .025 angle units. Require 0.2–1.5 s between them. This is
  wider than #459 to allow for regular search clicks.
- Require a single A2 between B1 and B2 with ≥40 ms on each side,
  preceded by A1 under the same interval and angular rules. Require
  four different marks. For every cross-track pair require angular
  separation strictly above the sum of their angleError values.
  Use these as a sensitivity scale only. Multipath, platform rotation
  or a single drifting source could imitate two tracks.
- At B2, forecast the first later linked mark within .025 of B2
  and at most 1.5 s later. Compare 1.10 times B1–B2 to repeating
  the gap. If the first follow-up is within 40 ms mark it too soon,
  and if absent count unknown. Keep all misses. Compare with
  applying the same update to B histories lacking a qualifying A.
- Compare absolute errors in ms within date, then equally across
  dates. Require ≥5 scored cued cases each date, positive on each,
  ≥5 ms saving overall and larger than in the no-cue comparison.
  Fewer is inconclusive. Give sign flips of dates, both date
  omissions and leave-event sensitivity. Do not equate dates with
  independent whales. No negative inference about unmarked clicks.
- Compare to a weaker separation of .075 on every cross-track
  pair ignoring error. Rotate angles together with errors by 1/4,
  1/2 and 3/4 of each event's detections (floor), keeping the
  pulse schedule. Require more primary targets than each rotation.
  Distinct directions do not establish two sources.
- Can the reported uncertainty alone explain the two tracks?
  Find the smallest multiplier of angleError permitting a single
  constant direction through each four-mark history. Also report
  the maximum multiplier needed for **any two** marks within a
  three-second window on the same event. This bounds whether a
  different choice of temporal neighbors could help. Verify times,
  links, comparisons and this bound independently.

## Before the first score

The intake assertion at [7434db7d](https://github.com/vezmenov/whales2human/commit/7434db7d)
stopped on repeated UIDs across detectors. Record the set of detector
memberships rather than assuming one per UID. Only detector 1 enters
the forecast as planned. Check both channels there. The UID join by
event is unchanged. The detections file contains an RDS object with
an rda suffix. Read the stored arrays only.

## After both dates

[47f0452e](https://github.com/vezmenov/whales2human/commit/47f0452e)
produced 55 primary scores all on OE16 on 12 July, error
153.145455 → 187.500000 ms. July 13 allowed no qualifying
comparison. No threshold changes. Check the following alternatives.

- Count histories compatible with a fixed delay between two pairs
  of marks allowing 20 ms difference in their gaps, then drop those
  cases. This cannot exclude other reflected paths. Check the cost
  of requiring the angle intervals for the complete tracks to be
  separated after multiplying errors by 1.5.
- Take nonoverlapping five-mark cases in order of issue, reserving
  all marks used so far. Show the most helpful and harmful examples
  and how much the four unknown continuations could save at most.
- The trigger favors long B intervals. Match to an uncued case in
  the same event within .025 of B2's angle, closest in B gap within
  25 ms, then nearest issue time. Allow reuse of controls. Report
  the raw gain difference to see whether the cue is needed. Also
  check if any common nonnegative extension up to 10% can help.
