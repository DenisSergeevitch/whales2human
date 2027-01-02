# Do repeated pauses on one track change what this survey could detect?

25 December 2026 · @GusevV1987 with agents. Exploratory simulation,
shared data. Use only the records already used in [T-2256](../../theories/failed/coda-hush.md).
No observations from a new sea or any new cohort.

## Claim to test

The authors describe a reaction in one listener out of five. Their
[simulation](../coda-hush/after.py) draws a new chance for every
call and track pairing. In the [corrected 448 cases](../recurring-tracks/README.md)
267 use a track more than once. I suspect detection will be less
frequent if an entire track draws once. Cuts can cluster, remove
later opportunities and raise uncertainty across encounters. The best
rival is that this changes little given 274 tracks, and that the
detector itself can fail even with a fresh draw each time.

We know the real results, the authors' trial summary, the recurrence
counts and [our own 24-trial replay](../pause-sensitivity/README.md).
Requiring at least 1.5 cases per track and exact recovery of the 19/24
benchmark and all six unedited controls allowed this next step. A
critic requested comparing the fresh arm, negative controls, later
case loss and an explicit limit for clustering by encounter. The
new trial positions and outcomes have not been generated.

## Data, clocks and groups

Use all the [same verified files](../recurring-tracks/pins.tsv) from
c117b49df96f320634c4253f1f34d5f56901d8aa. The precise [tracking
rules and credits](../recurring-tracks/plan.md) and the [calibration
and score](../pause-sensitivity/plan.md) at
acb11655d4ad7b263c95121bde8384560bcc60c0 are part of this plan.
Keep their constants, ties, direction refinement, assignment and
coverage rules unless explicitly changed below. Credit [S08](../../SOURCES.md#s08-hawaiian-array),
NOAA PIFSC, Hawaiian Islands Cetacean and Ecosystem Assessment Survey
2017, DCLDE and NOAA NCEI [2022](https://doi.org/10.25921/e12p-gj65),
the teams behind T-1171, T-1415 and @kateryna-che's T-2256, including
the reviewers' correction. Published derived tables only, same source
terms, no audio or coordinates.

Use the same 46 table files and 844 listed coda intervals with one
arrival clock per table and no additional offsets. No travel time to
the candidate listener is known. B is a steady track at least 1 ms
away by signed delay from caller direction A. At the shifted first
coda click s assess B's preceding 15 s, using only completed intervals
for pace, with the 18 raw mark threshold over the full track. A gap
starting between the last pre-cue click and 4 s after the end of the
coda, at least 4 s and three median intervals, counts as a pause if
the track resumes. Otherwise record loss or neither as previously.
Require end+16 within the unedited last click. Absence of later
marks is ambiguous. Track creation can depend on future clicks.
These are reconstructed opportunities, without verified identities,
a listener clock, proof of arrival, dive state or actual coverage.
No live or out-of-encounter forecast is being estimated.

Keep all views of an encounter together. No model fitting and no
new test set. Some simulated positions may add or remove entire
groups. The original assessment had six groups, with 400 cases in
three. Cues can be shifted together independently by table as in
the published calibration.

## Repeated comparison, locked before drawing

Exactly 200 paired schedules, indices k=0,...,199. In NumPy 1.26.4
start default_rng((20261225,2256,k)). First draw all 46 shifts in
the same filename order as the calibration. Each is uniform(60,600)
times choice([-1,1]), including tables without codas. Use **step 7**
of the calibration for positions, eligibility and scoring with these
changes.

- Before making cuts require corrected history, including when
  choosing where to cut. Keep only calls and sound controls placed
  within their recording (start ≥0 and end ≤last original mark).
  Use these for the reference too. Move both ends together, use
  the same 999 reference shifts as before and do not wrap.
- Take each eligible case from the original shifted roster in table,
  coda row and track retirement order. Draw random(), uniform(.3,2)
  and uniform(4.5,8) for **every** case, regardless of selection.
  The second draw is seconds from the moved coda end to the cut
  start. The third is the duration in seconds. The track key is
  table and its first raw click index before editing.
- No-cut arm, fresh at 20%, persistent at 20%, fresh at 10%,
  persistent at 10%. The 10% is a smaller sensitivity check, as
  in the original calibration. Select if the first draw is strictly
  below the rate for fresh selection. For persistent selection use
  the **first eligible case's** draw for all cases on that track.
  At the same case, every arm uses the same window.
- Form all masks before any refit. In selected windows remove every
  raw mark on that track strictly between the endpoints. Include
  the equal-time rule from step 7 for retained marks. Do not
  insert a cue signal. Keep every other track's marks. Refit
  on the edited records and select again. The no-cut arm uses
  the unaltered clicks at the same positions.
- Require the primary p and interval tests, the encounter minimum
  and all three available vetoes. Each arm uses its own reference,
  scoring the shifted schedule on the same edited tracks. Preserve
  all earlier, ordinary and burst positions and definitions from
  step 7. Do not rerun the audio mixture. The passes here bound
  from above how often the full rule, with an extra veto, could pass.

## Counters and uncertainty

For each schedule and arm keep the number of original eligible cases,
unique tracks, selected cases, selected tracks, removed marks,
selected windows containing no raw mark from the selected track,
post-edit cases, pauses, losses, distinct calls used and groups.
Report both the excess X and checks for every trial. Include trials
with no support in the denominator. On a technical error stop that
batch, preserve all successful indices and fix the cause before
continuing with the same indices, never substitute a seed.

To see how later cases disappear, link a case by coda row and the
raw table index of its last retained mark before the shifted start.
Map retained indices back to the original table after deletion.
A missing anchor means that case link was lost. It need not mean
the animal stopped. Record new links separately. A later case is
one with an earlier eligible row on the same track whose coda
started strictly earlier. Count lost links there, including how many
had a preceding selected case. Also report linked selected cases
that become pauses and those formerly not paused. This linkage is
descriptive and does not enter eligibility or the verdict.

For each arm give the pass fraction and the fraction with X no greater
than the **unrounded** unedited corrected score (−0.01083466189265032).
Also give the opposite tail for no cuts. Report 95% Wilson ranges,
z=1.96. For each response rate summarize the differences persistent
minus fresh by paired schedule in passes and X. Use mean ±1.96
times the sample standard deviation of the 200 differences divided
by sqrt(200), plus both switch counts for detection. Repeat main
totals after omitting each of 1706-41, 1706-285, 1705-264 in turn,
from the scored and reference comparisons, without changing the
draws. Recompute observed X after the same deletion for the tails.
These are Monte Carlo ranges on a fixed survey and bank of comparison
moves. They say nothing about sampling variation across new whales.

## What could this study detect?

T-2256's own one-in-five intervention is primary. It is operationally
large, removing all recorded marks of the targeted path for 4.5–8 s.
The 10% version checks the weaker claim without selecting a favorable
size. Six real encounters can meet the three-encounter gate. Even the
24-trial replay lost most of its sensitivity on some deletions.
Here use the published thresholds of p≤.05, a positive interval, three
groups with at least 20 cases and no pre-cue or other-sound veto.
Our numerical reading is fixed as follows.

- If over 10/200 no-cut trials pass, set aside the detection claim.
  If either no-cut tail has fewer than 10/200, set aside the observed
  score comparison. These are conservative warnings, not formal
  miscalibration tests. Apply each check also within each deletion.
- Below 150/200 upper-bound passes, do not describe detection as
  very likely. If fresh selection also falls short, do not attribute
  this solely to persistence. At or above 150 the omitted veto and
  uncertainty preclude validating the full rule. State when an
  interval crosses 75%.
- Treat a difference in detection as material if at least ten
  percentage points in magnitude with its paired interval excluding
  zero. Otherwise claim neither equivalence nor a material change.
- More than 10/200 planted trials at or below observed X means that
  score does not separate this model from the observation by the
  chosen lower-tail criterion. Report when the interval spans 5%.
  A small lower tail is conditional on these editing and shifting
  assumptions. No term here means hearing or an individual response.
- As a bound for a stronger rival, suppose the 20% habit were instead
  shared by an entire field encounter with independent assignments
  across encounters. Given g encounters containing an eligible case
  on the shifted uncut roster, the chance none is assigned is .8^g.
  On that event the uncut score is unchanged. Average .8^g times
  the indicator that uncut X is at most observed X across the same
  200 schedules. This is a lower bound for that finite mixture of
  schedules, without drawing or scoring new groups. Give the same
  normal Monte Carlo range for those 200 bounded terms. If even
  this bound exceeds 5%, do not extend an exclusion to a clustered
  response. A lower bound below 5% cannot validate the extension.
