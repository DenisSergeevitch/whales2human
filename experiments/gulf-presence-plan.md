# Do slower clicks predict a break in the faster group's detections?

2026-12-20 UTC · @vezmenov · new recording archive for this project.
Related [shared rhythm](../theories/current/shared-rhythm.md) and
[#382](https://github.com/DenisSergeevitch/whales2human/pull/382).
This is a test of the potential of a public annotation, exploratory
and retrospective. It cannot establish an individual reaction.

## Source and prior knowledge

John A. Hildebrand, Scripps, 2019, [GRIIDC](https://doi.org/10.7266/n7-qbmn-tq98)
R4.x267.180:0012, 218 monthly Tethys XMLs at MC, GC and DT in
the Gulf of Mexico, 2010–2017, CC0. I read metadata, readme,
filenames, tag names and the [Solsona-Berga et al. paper](https://doi.org/10.1002/rse2.278)
on these recordings. No row values, frequencies or transitions
examined yet. Published analysts could consider nearby bins over a
day and label stretches together. These classes are proxies inferred
from rhythm. They could be mutually exclusive by construction,
depend on later data or follow one animal changing speed. No
per-click attribution, distance, hearing, movement or real-time
availability assumed. Keep input files and locations out of git.

## Primary challenge

At the end of a full five-minute bin with fast-group B
(AdultFemale_Offspring) present now and in the preceding bin,
does the onset of a slow-group mark A (Adult_Male) predict
a break in B in the next five minutes? Require A absent in
the preceding bin. If A is present now, add .10 to the risk
of B missing next, cap at 1. Alternative is persistence of
the B label and tracking conditions, including recent click
counts. Requiring B now avoids calling an ongoing gap a response.
An unmarked B means a missing flag in an observed bin, never
silence. Require explicit consecutive rows of full 300 s effort
in the same station and UTC date, no duplicate timestamps and
positive click counts. No substitutions for missing rows. This
conditions even negatives on future detection and is not a
real-time test. Count excluded opportunities and check if joint
labels exist at all. Count at most one warning per continuous
B run for the main analysis, taking the first eligible warning.
Challenge with circular shifts of the A flag within continuous
valid daily stretches, preserving runs except for the wrap.
Check how many joint bins would even be expected under shifting.

Use 2010–13 to check structure and specify a simple baseline
before scoring. Keep 2014–17 separate by date, across stations.
MC changed location in 2014. Report sites separately and together.
Compare squared probability error averaged by UTC day for all
eligible decisions and separately when warned. Report counts and
direction by year and station, paired month resampling and the
effect of removing each station if estimable. Require at least
30 separate warnings across ten dates and two stations on each
side, ≥.005 saved when warned on later dates, positive gain at
each station with ten warnings, and improvement above 95% of
shifted warnings. Retire a nonpositive gain on adequate data.
Otherwise inconclusive. No biological promotion from these labels.

## If joint evidence fails

A change from B to A can look like displacement even if a single
label is allowed per bin. As a secondary check, after **two B-only
bins** and one isolated A-only label, count returns of B in the
next bin. Compare replacing A with middle only. Use the same
time, coverage and split rules and show counts by station. Report
return within the next three bins with all three observed as a
sensitivity check. For this descriptive comparison, B-only means
no middle or A, isolated means no other class in the same bin.
Show an assignment counterexample if the same table can be
generated without two simultaneous classes. Independently recount
the decisive results from the XMLs. Treat a missing opportunity
as a limit of the release, never a negative behavioral result.

## After development schema and margins, before reading transitions

The 2010–13 files have 820,235 rows, including 639,215 zero
counts without any class fields. Of 181,020 positive bins, 67
have fast and slow only, one all three. No transitions or
2014–17 labels examined. Expect few warnings. Use explicit
effort equal to 300 and positive count for all required bins.
Also show accepting zero counts in the outcome only, with
full effort. Zero means no released detection in this check.
One run is a contiguous string of valid B bins on one site-day.
Count the first warning in each run, drop any subsequent warned
rows from both scores. For shifts also show all joint bins.

Baseline from 2010–13 only, leave out the evaluation year on
development. Estimate the next-bin loss rate for B by station,
B run length (2, 3–5, 6–11, 12+), current and previous total
count (1–49, 50–149, 150–299, 300+), middle flag now and
whether time is in the first half of the UTC day. Use all
eligible training rows with no A in either bin. Back off each
cell toward station × run by adding 20 pseudo-observations
at that rate, smoothed with one break and one stay. Include an
always .10 increase and an opposite adjustment. Average errors
across decisions on a date before averaging dates. Estimate
uncertainty by resampling months with all sites together 1,999
times. For 999 rotations, choose independent offsets uniformly
including zero in each continuous positive full-effort stretch
on each site-day. Re-select warnings without changing the
baseline fit. Compare mean gain on warned dates. Seed 397.

Check the strongest measurement rival. A single bin labeled
twice at a handoff between runs may expose the next label.
Show isolated joint marks, neighbor classes, whether the next
bin still includes slow, and the same forecast with issue moved
one bin later while B remains. Also count and score against the
same day's time-reversed order using the same baseline function
refitted on reversed development sequences. This comparison
is diagnostic only. Test a synthetic label handoff by marking
slow one bin earlier at pure fast to pure slow boundaries with
no true joint bin. Preserve the same fast series. Do not treat
multiple flags as proof that any two whales were present.

## Development and final challenges before reading later labels

There were 22 warnings on 18 dates, 20 from MC. B was missing
10 times. Error .402405 → .330659, rotation tail .001 but the
reversed sequence saved more (.561788 → .457106). Only 67
full joint bins vs 326.1 under rotation. We miss the primary
support floor regardless of the later result. Keep the forecast
and the later test unchanged. The secondary comparison has
43 slow switches and 57 middle switches.

Check how many joint bins have fewer than two detections, or
fewer than four (one disjoint interval per class). Such bins
could use the surrounding context but cannot contain two
separately measured intervals. Check the same forecast with
middle entering in place of slow, requiring no slow both now
and before. As a sensitivity to repeated annotation, remove
the first warning from each B run if slow fails to recur in
the following bin. Also tabulate the complement. This uses
future information for diagnosis only. Keep every forecast.

Rerun the forward order and reversed controls on both periods.
Exclude zero or partial effort from all primary scores and from
known negatives. A separate reader should verify all warnings,
including location within the archive, and their probabilities
without using the first extraction or model code.

The first later run stopped on NaN while parsing, before any
forecast. A field audit found missing effort and eight missing
values per flag in the later XMLs. Treat any unknown flag in
a positive bin as unavailable for inputs and outcomes in all
tests, breaking continuity. Missing effort cannot equal 300.
Do not treat missing values as zeros. Rerun both periods.
