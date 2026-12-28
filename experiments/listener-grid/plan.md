# Can moving the listener grid change the one-minute conclusion?

27 December 2026 · @Serouce · exploratory measurement audit

[The slow-click guide](../../theories/current/slow-click-summary.md)
reports a small change in detected clicking around the first slow
click. [T-3151](../slow-silence-selection/marks.md) removed peaks
from the same two [T-2038](../slow-listeners/plan.md) deployments.
We keep every available peak and every caller label fixed. If just
moving the one-degree search grid changes the original four-point
decision, that conclusion needs a choice of search origin. A stable
average could still hide a change of sign at a particular direction.
We expect the four-point decision to survive the full grid step
and at least one always-matched case to have both signs in open
cells. Evaluate these expectations separately. A reversal confined
to exact boundaries cannot support the second expectation.

Known before scoring are the [original summary](../slow-listeners/test.txt)
(1,047 cases at 512 eligible beginnings, 54 weeks, −1.0 percentage
point, interval −2.7 to +0.5), the 1,018 of 1,047 nearby matches
using rounded axes in [T-3151](../slow-silence-selection/marks.txt)
and our earlier local check of the **caller** grid. Moving that
different 4° grid changed a recorded onset by 41.073 s in one
deliberately selected recording. [T-3626](https://github.com/DenisSergeevitch/whales2human/pull/3626)
used the same dates to audit angular drift. [T-3823](https://github.com/DenisSergeevitch/whales2human/pull/3823)
considers movement out of a cone. Here no sound or path moves.
We have not scored this sweep of **listener** grids.

## Files and clocks

Use the eight [SHA-256 inputs](inputs.sha256). Take the six 2022
and 2024 CSVs from [slow-listeners](../slow-listeners/), revision
`5e34f90c5a51a0ab98837e8e138d4f38f9493fa7`. Use the two complete
[peak tables](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
from @lemonleks's [T-2986](../../tools/whale-minutes.md). Credit to
@abarsegov for detection and the original tables, @yesetsissenov for
the archive work and @ivan-magda for the selection check. University
of New Hampshire and JASCO Applied Sciences, 2025, [AEON at NOAA](https://doi.org/10.25921/3xxc-dy12),
[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) and
[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). Original terms
unclear, attribution requested, no warranty. No waveform redistribution.

AMAR511 and AMAR370, all available files in those CSVs, no 2023
development data. All dates already examined. Group simultaneous
views by file, then its UTC start date and week (whole minutes since
1970 divided by 10,080, floored). No training, holdout or independent
encounters claimed. Use the common recorder clock, zero added offset.
A is the direction of a slow series, B a sector with usual clicks.
Measured at file end. There is no identified receiver, exposure time,
heading or depth. Reflections, switches, [masking](../../tools/known-faults.csv)
and actual motion remain possible. This tests the published observed
score including its masking, with no inference about silent animals.

## Reproduce and fix the observations

Reproduce [slow.py](../slow-listeners/slow.py) from the printed
tables first. Sort bouts in each file by begin. Require the printed
begin time t at least 60 s from each file end and strictly more than
90 s after the immediately preceding start, even if that start was
excluded. Use every eligible start, including files with no original
listener. Count each row marked listener once per eligible start.
In each five-second bin at least two clicks means active. The split
is i = round(t/5), nearest integer with ties to even. Count active
bins in i−12 through i−1 and i through i+11. Bins are left closed,
right open. For printed rows read base-36 counts. For fresh detections
use peak seconds. Let D be the sum of after minus before counts and
N the number of start–direction pairs. Report 100 D/(12 N) points.

Follow the [rounded-axis reconstruction](../slow-silence-selection/marks.py)
from the [review](https://github.com/DenisSergeevitch/whales2human/pull/3151#issuecomment-8082461275).
Join by season and UTC timestamp in the recording name. With DuckDB
select all peak rows where loud > 11.8, alike > 0.4 and
abs(sqrt(x*x + y*y + up*up) − 1) < 0.12. Use the stored column
precision for those expressions. Sort by second. Take direction
in degrees as atan2(v·b, v·a) in double precision, v=(x,y,up).
For 2022 use a=(.877,.433,−.208), b=(−.410,.900,.145).
For 2024 use a=(−.573,−.754,.320), b=(−.721,.650,.240).
These axes were fitted on these recordings. Discard peaks at
circular distance ≤15° from any printed bout direction in the file,
including ineligible bouts. No other screen, no assigned track or
echo label. Round remaining directions to 0.000001° (nearest even)
for reproducible boundary arithmetic. Check unrounded phase zero too.
The signed change for a case is the integer difference of active
bin counts. Check all printed listener centres are whole degrees
and separated by ≥13° within file. Include zero and the cell just
above it separately even if no peak lies at that boundary.

## A full step of the grid

For phase p in [0°,1°), try centres −180°+p through 179°+p in
increasing order. Count all remaining peaks strictly within 6°
of each centre, circularly. While a count is at least 30, take
the largest, first centre on ties. Accept it if at least 20
successive gaps among those peaks are strictly between 0.25 and
1.6 s. Always suppress centres strictly less than 13° from the
chosen centre, even on failure. Suppress centres only. Reapply the
selection to the whole file before measuring any minute.

Membership changes only at the fractional part of a peak's bearing
in degrees. Enumerate the open intervals between these values and
each boundary separately, including zero. At a boundary both
centres exactly six degrees away exclude that peak. Use integer
comparisons, including half units for midpoints. Keep scan priority
attached to the same index throughout. A full step with the same
tie priority is not assumed. This audit covers the specified one-step
family. As a separate stress reverse the priority and repeat.

Use one common phase for all files in each deployment. The two
deployments may have different phases. Count all fresh directions,
including ones with no old counterpart. Report cases, active counts,
weeks, files and dates at zero, and extrema of N and the pooled
change across allowed choices. Compare also a single common phase
for the two deployments. Preserve all disqualifications. Show each
season and repeat without the week with most original cases, earliest
on a tie. Repeat the primary check rounding to 0.0001° instead.

## What could this study detect?

This is a finite test of a measurement, not a search for a biological
absence. Use the original small-change rule only. Require ≥300 cases
and ≥12 weeks. Draw the number of observed weeks with replacement
from sorted weeks, 4,000 times from NumPy default_rng(0), retaining
all opportunities and files within each selected week. Use the 2.5
and 97.5 linear percentiles. Both must lie strictly inside ±4 points.
If the set of contributing weeks differs by phase, report it, repeat
the draw on each distinct supported set. Empty ratios are unsupported.

For each draw separately minimize and maximize the ratio over all
pairs of phases, using weekly sums. For example, to minimize D/N
at a trial value r, minimize D−rN within each season and add. At
zero the trial ratio is sharp. Update r to the chosen ratio until
stable, comparing integer cross-products. Use maxima for the other
end. Take the lower percentile of the minima and the upper percentile
of the maxima. This deliberately wide envelope covers every fixed
choice with these draws. It is not a confidence interval for a
data-chosen angle. Passing it proves stability of the four-point
decision in this reconstruction. A single fixed pair whose own
interval fails disproves stability. If the envelope crosses and
neither point extremum nor phase zero gives such a witness, report
unresolved unless an exhaustive fixed-choice check settles it.
Report the original and reconstructed baselines separately.
Do not interpret the result as a test for any response, use new
biological language or move the translation bar.

## Local diagnostic and independent check

Use the closest fresh centre within 6° inclusive of each published
listener, separately at every phase. An exact distance tie is
unresolved. Record how many original cases have a nearby centre
at zero, anywhere and throughout. Count those showing both strictly
positive and strictly negative changes at some two phases. Record
how many do so in open cells alone and how many while always matched.
Also report how many original file–starts have opposite signs for
their sum across all fresh directions. Missing support or zero alone
never reverses a sign. No direction is assumed to name one whale.

Test synthetic boundaries, wrapping, count and gap cutoffs, suppression
and tie cases against direct enumeration. Independently regroup peaks
at phase zero and the fixed extrema. Verify the ratio search on small
products by exhaustive enumeration and check key counts with a second
calculation. Count discrepancies openly. Run from this folder with
Python 3.11+, NumPy and DuckDB using `python3 -I run.py PEAKS` and
`python3 -I check.py PEAKS`, where PEAKS holds both Parquet files.
Publish code and aggregate summaries only.
