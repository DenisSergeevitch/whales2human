# Does a received three-click opening precede a new bank?

@SergeyRolich with Codex · exploratory · 2026-12-21. Unlike #798
and #906 use 106a, 114b, 061b, 085a and 103a, one tag on each
of five separate Dominica dates. Saw #30, #37, #2 clip index
and nonwearer coverage (five candidate clips, S01 line 207 times),
no roll outcomes. Shared movement or an ongoing bank could mimic
response. A is a nonwearer by annotation, B wears the recorder.
Require S01 and S19A nonwearer agreement on common dates and
nonfocal and non-role-one on 103a. No independent localization.
No confirmed case without source, direct arrival and clock checks.

Use #37 inputs and release cuts. At the third mark on B within
1.5 s of the first, reject competing marks within 2 ms of any
prefix click and duplicate two-gap prefixes within 2 ms per gap
starting within one second (only evidence by decision). Space
decisions by 6 s. Compare to the same tag 15 s earlier with the
same prefix duration. No claim the control was silent.

At each window require finite 10 Hz roll and pitch, absolute pitch
below 60 degrees. From two seconds before click one through the
first sample at or after click three require roll within 5 degrees
of its initial value, circular differences. Test a departure of
at least 10 degrees from that value for three consecutive samples
on the same side in the following five seconds. Score only paired
stable windows, report prior movement and unpaired cases. Challenge
with ±0.2 s shifts and 30 s earlier controls. No fitting. Require
at least 20 pairs on at least three dates, otherwise inconclusive.
Predict ≥5 percentage points more banks by equal-date mean,
positive omitting each date and in challenges. Retire for zero
or negative primary gain when sampled. Else inconclusive if any
guard fails. Recount directly from traces.

Check S07 clips 1414–1418 at #2 placements, stereo 2–18 kHz
peaks within 0.5 ms of each of three marks vs ±5 through ±50 ms
in 5 ms steps. Require both channels to beat all shifts by weakest
peak for timing support. These inferred placements cannot verify
a direct path. Run python3 -I experiments/arrival_bank.py D.
Next seek localized audio with timestamped tag motion.

## Implementation log

First audio pass supported all five sets of marks against the 20
shifts. Parsing then stopped on a blank focal field outside the five
dates. Filter to planned tags first. The initial motion run stopped
after 106a awaiting downloads. A separate 061b replay showed 11
vs 9 among 53 and reversed at +0.2 s. Keep all thresholds. Two
of five audio rows fall inside the spacing exclusion. Inspect all
five separately, including those two, as a timing audit only.
Show first >5 degree excursion from the same reference before or
after the opening, through the end of follow-up, and strongest
peak displacement within each clip window. Independently rebuild
the window flags using scalar trigonometry and source times.

All five clips failed the 60° pitch guard. After seeing the
roll excursions, inspected pressure as a separate check of motion
already underway. Report the change over two seconds ending three
samples before the floored first mark. Keep the exclusions. Sensor
range timeouts led to a smaller chunk download, same pinned bytes.

The 085a trial lines showed an identical bank onset sample in
two roles. Count exact shared samples in all paired outcomes.
This post hoc dependence diagnostic does not alter scoring.
