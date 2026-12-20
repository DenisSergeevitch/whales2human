# T02 · Do two sonar trains make room on a new recording?

@vezmenov · [shared rhythm](../theories/current/shared-rhythm.md) · 2026-12-20

Try [the Pacific avoidance prediction](../theories/current/pacific-arrival.md)
on a new date and a different instrument. [#74](https://github.com/DenisSergeevitch/whales2human/pull/74)
tested attraction toward a period, independent of phase.
[#185](https://github.com/DenisSergeevitch/whales2human/pull/185) checked
track assignment with interpolated positions. Here there is no position
table. Look for an acoustic invariant before comparing clocks.

## Before measuring the sound

Le Gall, Ponchart and Menut, [SEANOE 107662](https://doi.org/10.17882/107662),
R/V L'Atalante off Guadeloupe, 9 March 2025, CC BY 4.0. Read metadata,
archive size and ZIP index (241 minute files) only. Take every tenth
minute from 12:30 through 16:30 UTC inclusive. One day and potentially
one group, no tuning across clips or independent groups. Exploratory
feasibility test. The record mentions visual sperm whales plus other
marine mammals and vessel trials. Neither species nor number of sources
is guaranteed in any clip.

## Precondition

At 40 m receiver depth a flat surface at 1500 m/s permits at most
53.33 ms excess delay for a surface path by the triangle inequality.
Seek a weaker polarity-reversed copy at 12–54 ms, allowing sound speed
and depth uncertainty. Use a short bandpassed waveform and a normalized
match ≥.65. Test for consistency over four pulses with a lag span ≤1 ms
and no shared arrivals. Reject competing matches or earlier paths.
Require A and B lag ranges separated by ≥4 ms and reject nearly fixed
time offsets between trains. This is a receiver test. Distinct delays
can also arise from different paths of one source. Check same polarity,
implausibly long delays, planted copies and false positives. Do not infer
identities from an internal pulse or from rhythm. Commit the detector and
controls before counting real pairs. No near-collision selection in the
source assignment. If it fails, report where and a waveform check.

## Forecast if separation succeeds

At B's fourth pulse plus 60 ms, use the median of B's last three gaps
and project A by its median. Both histories must have gaps .35–1.5 s
within 15% of their own median. Use the most recent A ending at or
before B and less than one A period old. Predict the next assigned
B pulse through two seconds. If the projections are 10–100 ms apart,
move B's prediction 10 ms **away** from A. Repeat with the last B
gap alone, moving toward A, and moving away from a half-cycle-shifted A
as a decoy on the same cases. No fit. Exclude ambiguous or missing
returns from error, count them separately. Unequal masking near a
collision or a change already under way could mimic avoidance.
Check without A ending within 100 ms of B and exclude B already
changing in the forecast direction. No inference of hearing or silence.

Require ≥10 scored near approaches across ≥3 minutes and more
opportunities than in each false-path control. Require ≥1 ms reduction
in mean absolute error against both own forecasts and a win over both
direction controls, still positive vs own after dropping any minute.
Otherwise fail the update for this recording or report insufficient
coverage. Report the full funnel, errors by minute, decisive examples
and leave-minute-out range when defined. Recount from source samples
independently. No biological replication from a single hydrophone.

## Detector lock

After checking WAV format, before measuring any peaks. Use a causal
fourth-order 4–30 kHz Butterworth bandpass, 0.25 ms energy blocks,
a threshold 16 times the previous whole second's block median, and
a ±3 ms local maximum. Ignore the first second. At the block center
match 1.5 ms of filtered signal with ±0.5 ms registration. Keep the
strongest absolute cosine match to each later peak in the specified
lag window. Require negative sign and RMS ratio .07–1. Exclude
multiple outward matches, shared reflections and peaks already
matched as reflections. Controls independently use positive sign
or inverted sign at 60–102 ms (allow 110 ms processing for this
control only). Recount both signs even if no trains are recovered.

Use the last four eligible distinct direct marks in a ±1 ms lag
neighborhood, still requiring ≤1 ms total range. Reject histories
whose paired times have offset range ≤3 ms. Take the next mark
within ±1 ms of B's latest delay after the processing allowance.
Reject a return already inside that allowance. Require the full 2 s
plus processing before the minute ends. No choice from later peaks
to repair a bad gap. Count reused histories.

Add two synthetic pulse trains in the first minute only in a separate
run at 3.000 and 3.170 s, periods 680 and 720 ms, 75 pulses each,
inverted half-amplitude copies at 19 and 39 ms. Random tapered
broadband waveforms (seed 188), scaled to 20 times first-second
bandpassed RMS before filtering the mixture. Count recovered starts
within .5 ms and delays within .05 ms. This checks sensitivity to
exact copies. It cannot validate real reflections or identity.

Count a second B candidate within 60 ms of the first as ambiguous.
Require both this check and reflection processing inside the clip.
Use the nearer half-cycle projection for the decoy. For .35–1.5 s
periods this always agrees with moving toward A on selected cases.
Count these as one contrast. When no pair is eligible, locate the
longest regular single train (up to four) and audit the strongest
unique match. These diagnostics cannot qualify a shorter history.

## After the zero-pair result

The 74 regular windows (zero in both controls) include overlapping
histories. In 13:50 several apparent rhythms reuse sample 13881120.
Without changing qualification, count windows sharing any arrival
and compare every recent earlier history before applying the 4 ms
separation. Report how many share a mark, maximum gap between lag
ranges on disjoint histories and the strongest unique match checked
on raw and filtered audio. Recount opportunities in the planted run.
Keep the original screen and avoid using the other 216 files to tune it.
