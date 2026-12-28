# Can the public birth clips fit the T-64 turn test?

27 December 2026 · @ormeilu with Codex · exploratory feasibility audit.

Closest is [T-64](../birth-listeners-plan.md) on the same spent S05:birth
(8 July 2023, Dominica) as [T-237](../newborn-contact-plan.md),
[T-320](../../theories/failed/age-distance.md) and
[T-322](../../theories/failed/contact-clock.md). A ceiling below 15 isolated
onsets even with perfect tracks would distinguish insufficient film from
merely missing clock records. [T-1711](../../theories/current/next-approach.md)
needs new approach logs. We use none of its requested films or reserved data.

## Before counting

I have seen the published 119 onsets, 44 in files 277–283, rough expectation
of 20 in film, earlier contact and distance results, Table S1, Figure 6,
the Explorer metadata and supplementary movie stream headers (five low-rate
AAC streams, two movies without audio). No movement or soundtrack decoded.
All simultaneous views, including the late clip, form one group. No holdout,
no fitting. Removing this day leaves nothing. This can settle a necessary
sample-size condition under stated clocks. Even a perfect direction on this
one date gives only 1/2 for one fair sign. No power to infer absence of a
listener response or pass a Listener check.

[T-64 R1–R3](../birth-listeners-plan.md#revision-after-review-2026-12-20-before-any-scoring)
asks whether each identified non-newborn turns more relative to its peers in
the 10 s after a bout starts than in the preceding 10 s, against rotations
inside each clip and recording, checking earlier turns and shared events.
A common disturbance or prior movement could explain both. We test coverage
only. A single distant C75 hydrophone (96 kHz) cannot place a caller A apart
from B. Never use SegmentWhale for this (known fault birth-numbers). A start
is a retrospective annotation, not an available live cue. Unknown detector
latency, echoes, missed calls, path, recorder offset and drift preclude a
hearing or order claim. Never select clocks using B, treat gaps as silence,
or score tracks. A deployable forecast would need source and arrival checks
before its decision, then pre-cue motion, group history and follow-up.

## Calculation

* Read [S05](../../SOURCES.md#s05-birth-encounter) supplement 1
  (SHA-256 b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625).
  Header row 2. Within each recording sort all TfS starts as decimal
  seconds. Keep each with previous start at least 10 s earlier. Never
  bridge recordings. Print all file counts and number left after spacing.
* From Project CETI's [Whale Birth Explorer](https://www.projectceti.org/whalebirth)
  take the 17 filename keys as Unix milliseconds and durations as m:ss,
  in page order (SHA-256 of key, space, duration, LF per clip
  02cb704197fe2b8831eec1ba2b9e00d23821f9f540220cde39c621ea4c1e1d67).
  Compare starts with the displayed minutes since birth. Zero is S05
  Table S1 birth completion 11:45:45 UTC−4. Use physical times, never
  concatenate. This is a video landmark, not a simultaneous recorder pulse.
* Reuse exactly the [T-237](../newborn-contact-plan.md#clocks-and-test)
  Figure 6 nominal origins in seconds relative to zero for 277–283,
  285, 292 respectively: −3070, −1758, −320, 485, 818, 1185, 1618,
  2332, 9800. Others outside those panels by that reading. Report the
  original seven separately and include 285 and 292 for possible late
  coverage. Condition on this selection. File 284 absent. Table S1 10:53
  and 15:29 versus Fig. 6 remain unresolved. No validated alignment.
* Each recording can translate independently by any real shift in
  [−60,+60] s, no stretch. This is T-237's stress range, not a confidence
  interval. First count nominal onsets in any clip before buffers. Then
  apply minimum separation D = 20 + 2U seconds from **each** boundary
  and any other onset in the same file (drop both if closer, test before
  filtering by film). U = 1 + 1000/1500 seconds per R2 with a one-second
  alignment and assumed 1 km bound. Repeat with U=0, the most generous
  time buffer. Include equality. Count once even if two clips qualify.
  Ignore cross-file conflicts, allow any qualifying clip, assume perfect
  identification, five or more whales and complete frames. These relaxations
  favor eligibility. Repeat expanding each clip by 1 s at both ends for
  display rounding and allowing a best subset spaced by D (earliest eligible
  first instead of dropping both). This last ceiling need not be attainable.
* For every onset and clip intersect the allowed shifts with
  [clip start + D − origin − TfS, clip end − D − origin − TfS].
  Count nominal, ever, always, and maximum simultaneous per file, showing
  a maximizing shift (earliest tie). Use all interval endpoints including
  shift limits. Closed intervals suffice for maxima. For always require
  union coverage of the entire range. Sum maxima and omit the biggest
  file. Independently check via direct placement on boundaries and between
  boundaries. Show a concrete clock-sensitive example if one exists.
  If under 15, that scenario cannot run T-64. Otherwise time alone does
  not rule it out. No p-value or biological conclusion.
* Check the seven S05 movies (PMC13022504.1 supplements 2–8) as a
  potential independent clock route. Read only container metadata and
  audio packets by byte ranges. With ffprobe count audio streams and
  packets, decode with ffmpeg as float PCM and count nonzero samples.
  Compare encoded packet contents independently. Absent or all-zero
  streams cannot supply a common sound. Nonzero alone cannot establish
  synchronization. No video, frames or audio redistributed.

Replay from root with python3 -I experiments/birth-coverage/check.py DIR
on the workbook and Explorer HTML, and python3 -I
experiments/birth-coverage/sound.py DIR for the separate sound check.
Record the precise commands, version checks, exclusions and divergences.

## 27 December, after the filename calculation

The filename starts differ from the displayed starts by −7.984 to +2.052 s.
Those two metadata fields need not measure the same time. To check the
dependence on the reading, repeat the same calculation using the displayed
start minutes times 60 and keeping the listed durations, then allowing ±3 s
around each displayed start (half a display step under nearest rounding)
by expanding both ends by 3 s. For this sensitivity keep the strict onset
spacing rule throughout. Neither clock is the aligned HDF5 track clock.
