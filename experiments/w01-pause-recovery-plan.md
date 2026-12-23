# T03 · Does a W01 gap start a sustained slowdown?

## Prediction and rival

When the first [W01](../discoveries/closing.md) gap of at least 100 ms
ends at click nine or later, predict the time of the next mark in that
annotation, conditional on the catalogue including it. Compare a return
to the median of the three gaps immediately before the long gap with a
slow state that partially relaxes. The latter predicts the geometric
mean of the long gap and the recent median, halfway back on a log scale.
Carrying the long gap unchanged is a descriptive third prediction.
Use the same marks for all three, and issue all predictions at the end
of the long gap. Report the lag to the very next marked click, with no
additional wait or filtering. Each annotation yields at most one trial.

The prior gaps are the only measured history. Both explanations concern
the same provisionally annotated train from an unverified caller and an
observer at the recorder clock. A nearby whale could have heard the
train, but the catalogue does not support a receiver assignment,
arrival-time bound, behavior forecast, continuous coverage, or direct
path and echo checks. A transient gap, a missed click, a mix of callers,
and an annotation policy can all produce a short marked continuation.

## Data and exclusions

Use Hersh et al. and the Pacific field teams' [S02 v2](../SOURCES.md#s02-pacific-codas)
`pacific_coda_data.csv`, SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
Keep original table bytes private. Terms for separately redistributing
this table are unspecified. All 47 W01 trigger dates are reused, there
is no fit or held-out encounter, and the date is only a cluster proxy.
Keep all recorded views on the same date together. Exclude incomplete
dates and dates disagreeing with the year field. The source ledger lists
37 such rows and reports that none qualifies for W01. Raw coverage and
cross-date duplicate encounters cannot be verified from adjacent rows.

Use the unaltered `closing.opening` and W01 first-crossing rule. Log short
rows, dates excluded, failed openings, no crossing and crossings with
no marked continuation. A missing continuation contributes to coverage,
not forecast loss or inferred silence. Report counts separately for one,
two and three or more remaining marks to expose survivor selection, and
show the full set of misses by source row locator in the private replay
output. Neither final length nor the next gap enters a forecast.

## Score and stopping rule

Take absolute natural-log timing error. Report each date's mean error
for each model and take the mean of equally weighted dates. A positive
paired gain is relaxed-slow error minus return error. Require at least
20 scored rows on eight dates. For a positive or opposite interpretation,
require gain of at least +0.05 or at most -0.05 log units respectively,
a 95% equal-date percentile bootstrap interval excluding zero with 9,999
resamples (seed 26122204), and the same sign after removing any one date.
Otherwise call the contrast inconclusive. The negative sign fixes an
encoding error in the first commit, before opening any outcomes. Dates can share whales and
annotation practices, so the bootstrap is descriptive. No parameter is
fit. Repeat descriptively on rows whose earlier three-gap median is below
100 ms, and report the most populated date and the full leave-date-out
range. No threshold will be tuned after opening the outcomes.

Known in advance: W01 reported 285 forecasts, 268 within two, and 129
with matched peers on 28 dates. [#1299](https://github.com/DenisSergeevitch/whales2human/pull/1299)
compared direction in completed rows. [#1177](../theories/failed/w01-count-clock.md)
tested a stopping hazard. [#786](../theories/failed/w01-missed-tenth.md)
showed that simulated dropped clicks can create apparent W01 alarms.
No next-gap contrast from this analysis has been seen. Losing or winning
here does not change the count-based forecast or settle T03's boundary
question. With indistinguishable models, the next decisive test is blind
continuation scoring on continuous new audio with full source coverage.


Coordinator's PR survey: #184 separates automatic hits by final length;
#206 compares clan and annotation practice; #154 changes the alarm
threshold; #1291 compares initial tempo and slowdown; #501 and #510
look for another marked voice. This plan keeps the cue fixed and scores
the next interval in that same annotation. The result is conditional
on survival past the cue and cannot distinguish production from
annotation or sample selection.

## Replay

From the checkout root, run `python -I experiments/w01_pause_recovery.py
S02.csv --details private.csv` and `python -I
experiments/w01_pause_recovery_check.py S02.csv private.csv`, passing the
original outside the checkout and writing details outside it. Both will
verify the input hash. The check will reconstruct decisions from source
intervals by a second implementation. Check that deleting all marks
after the trigger leaves its forecasts identical.
