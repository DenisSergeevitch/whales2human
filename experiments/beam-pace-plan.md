# Does a rise in received level on A predict B speeding up?

[T02](../theories/current/array-pace.md) · @vezmenov · 21 December 2026 UTC.

A stronger click from another animal could mark a turn toward
a shared target before B accelerates. A turn relative to the
receiver, common fading or masking of a weak return could
also change levels. Test the next recorded interval only. No
proof of direction of a beam, reception at B, species or identity.

## Sources and split

- [BOMBYX](https://doi.org/10.1038/s41598-022-05917-1), Poupard
  et al. (2022). I examined both minutes and their pulse times
  while [checking #421](https://github.com/DenisSergeevitch/whales2human/pull/421#issuecomment-7897338917).
  Exploratory detector control. The authors describe one whale
  in clip 1, two in clip 2. Timing-only cues there are separate.
- Whalesafari Andenes [Bleik 2011](https://doi.org/10.17632/98j23jpzfn.2),
  CC BY 4.0, [Cosentino et al.](https://doi.org/10.1111/mms.70057).
  Usual clicks before orcas and after resurfacing. Develop on
  seconds 0–300, then check 300–3300 and 6000–8400 separately,
  resetting history. I have seen the description, file properties
  and the 4320–4800 s clang section in
  [#382](https://github.com/DenisSergeevitch/whales2human/pull/382).
  The new windows are unexamined. Count as one date.
- Separate survey [CCES](https://doi.org/10.25921/dyh7-sb91),
  [field methods](https://doi.org/10.25923/w5xx-jz73),
  [Adrift](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9).
  Drifts 4 and 17. First-minute Pm count 25–49 inclusive,
  excluding all recordings in [#279](https://github.com/DenisSergeevitch/whales2human/pull/279)
  and [#415](https://github.com/DenisSergeevitch/whales2human/pull/415).
  Expect 102 new recordings. Names and marker counts inspected.
  Use only seconds 60 onward for B anchors, with history in the
  same file. Report dates already in #415 separately from dates
  new to that study and disclose overlap with #279. No adjustment
  fitted within CCES. Use its scores for the decision, separate
  from both earlier sources.

## Assignment before prediction

Measure arrival delay on two sensors from normalized correlation.
Track distinct lag groups with four consecutive pulses each.
Require nonoverlapping pulses and reject echoes by testing for a
common delay and stretch in any three pairs as in #415. Additional
test suggested by the two-author-example contrast in #421.
Compare the strongest 3–10 ms peak of mean absolute normalized
autocorrelation of each four-click history, sensors separately.
Use 8 ms before to 20 ms after each pulse. Require agreement
within .20 ms across channels on both paths and at least .50 ms
between paths on each channel. These are features of waveforms.
Multipath and aspect can also change the peaks. Report the same
detector without this check and test it on the single-whale clip.
Freeze peak picking, tracking and exclusion details after pilot
waveforms and before scoring or inspecting later windows. Report
false splits, clipping, intervening arrivals and unresolved cases.

## Forecast

At B4 plus 50 ms, use the most recent A4 between 50 ms and
1.25 s before B4. All three prior gaps per path must be
0.30–1.40 s with largest/smallest ≤1.5. No detected B return
during processing. Take the next detected B within 1.5 s,
without using future regularity. Report missing and competing
returns. No inference of silence. Score absolute error in ms.

- Last repeats B's latest gap. Also report its three-gap median.
  Shared starts at Last, adding one eighth the change from A's
  first to second gap and one eighth of B's corresponding change.
  These control for both rhythms without A's latest level.
- A rise of ≥6 dB on **both** sensors over the median of the
  preceding three click levels predicts a gap 2% of Last shorter
  than Shared. Test the opposite, the same cue on B alone,
  the previous level change on A (A3 vs first two) and applying
  the correction to Last directly. Compare to moving always.
- Average within UTC date then equally across dates. Require
  ≥10 warnings and ≥10 other cases on at least three dates across
  both CCES deployments. Require ≥1 ms mean saving over Shared,
  beating Last and all controls, surviving every date and drift
  omission, a one-sided tail ≤.05 in 999 within-file circular
  warning rotations and positive saving even allowing unresolved
  cases the unfavorable maximum change in absolute error.
  Failure with support retires the rule. Insufficient coverage
  leaves it inconclusive. Show the largest group's influence,
  an independent recount, native checks and all failed attempts.

## Detector commitment

In the first 300 s at Bleik, 1,873 first-channel peaks at 4×
the previous second's RMS median, with 15 ms suppression and
2.5–18 kHz filtering. At ≥.65 absolute correlation, .10 lead and
3× on the second sensor, 216 passed. 171 were at lag zero,
191 with negative correlation. Trying 4–16 and 1–8 kHz gave
181 and 269, both dominated by zero lag too. A .60 cutoff
and .05 margin in the original band gave 434 of which 262
were at zero. These could be interference. Use .65 and .10,
excluding exact zero lag for this recorder. Keep both signs,
requiring consistent polarity for each train. Use ±150 samples,
a 52-sample reference and at most five samples drift per
click. No claim of calibrated spacing. Process in 60 s units
with a 1 s pad either side if available. Ignore the first
second per recording or split for level calibration.

Use the reviewed #421 detector for BOMBYX (5×, 3×, positive
.65, .10 margin, ±66 samples, 60-sample reference). Search
all lags, including the single-whale example, without fixing
centers. Calibrate using seconds 0–20. Score from second 20.
For CCES use #415's causal bandpass after conversion to 96 kHz,
previous quarter second as reference, 18× and 10× in power,
.78 absolute correlation, .05 margin, half-pulse witness, 16
sample tracking and 9.1 m limit. In every set take 20 ms
refractory time in the same lag gate. Require a minimum
cross-path separation of 3 tracking radii at every pairing.
Never merge competing histories. Each cross-path pulse pair
must be ≥30 ms apart, with the additional fixed and moving
copy vetoes of #415. Exclude clipped waveform windows from
histories. Report clipped returns among unresolved cases.
The last 1.55 s cannot supply B anchors. Exclude returns
already underway at issue and require unambiguous continuity
of lag and correlation sign to score. Compare to the same
cases before requiring distinct autocorrelation peaks, keeping
the most recent timing-qualified A fixed. Use Gaussian
smoothing σ=26 µs for autocorrelations, .4 ms RMS centered
on each arrival (19 samples on CCES as in #415), dB relative
to full scale. Check relative lags at native rate with a
zero-phase 6–18 kHz filter, tolerance 25 µs. No threshold
selected on a forecast.

## Before the CCES run

BOMBYX clip 1 gave 38 regular histories, zero pairs. Clip 2
gave 72 scores and one unresolved before the within-click
test, 56 and one after. Zero A rise warnings in the scoring
window. Bleik pilot, before and after gave 0, 2 and 4 regular
histories respectively and no pairs. Keep these coverage
failures. The downloaded file list shows drift 4 extends into
October. Correct the unrun CCES subgroup code to use each
file's drift metadata instead of a calendar split. No change
to the primary forecast or detector. Do not select a lower
level rise threshold.

## Exploratory challenges after the 102-file transfer

480 scored with the waveform check, 19 warned. Shared 77.360
to 77.182 ms, rotation tail .032, Last 76.848. No date has
ten warnings. Both wins on 9 November used the same A pulse.
Before the waveform test 3,717 scored and the rule lost.
Do not promote this result.

1. Thin to the first issue per A4 per file, including unresolved
   cases in deciding which issue came first. Recompute the same
   comparisons and rotations. Also require all nine native lags
   within 25 µs, and report event weighting.
2. Try to break the directional improvement on the 117 files
   with ≥50 markers in [#415](https://github.com/DenisSergeevitch/whales2human/pull/415).
   Same two deployments, many overlapping dates, disjoint files.
   I already know their timing results and inspected specific
   returns. Use the same detector, assignment checks, level
   trigger and scores, including thinning. No pooling with the
   102 and no independent confirmation claim. A loss there
   challenges whether even the small gain transfers to busier
   minutes. Keep the original inconclusive verdict regardless.
