# Does an overlapping return predict the spare hydrophone too?

28 December 2026 · T-3326 · @ormeilu with OpenAI Codex · exploratory measurement audit

[The closest test](../ble-missing-middle/mixtures.md#second-test-with-cancellation)
gave zero alarms on copies taking the original path. On the very same Blake
encounters as [the field check](../ble-missing-middle/echoes.md), if a
realistic second path also passes a bidirectional test on a withheld channel,
recovering two components need not mean recovering two emitters.

[Question guide](../../theories/current/listener-summary.md) ·
[#3326](https://github.com/DenisSergeevitch/whales2human/pull/3326) ·
[#3724](../ble-pause-clock/README.md) shows why missing a beat matters.
[#3971](https://github.com/DenisSergeevitch/whales2human/pull/3971)
uses spacing and [#3991](https://github.com/DenisSergeevitch/whales2human/pull/3991)
compares distinct pulses. Here we erase the spacing by adding the two
centres. [#3726](../../theories/failed/echo-witness.md) challenged waveform
similarity with distorted copies elsewhere. We ask about spatial prediction
from real neighbouring pulses. Neither the old plane-wave rule nor the
four-channel cancellation rule is being rescored.

## Sample fixed before mixing

Use exactly the [paired worksheet](../ble-missing-middle/echo-pairs.csv)
at 9b618b8213 (SHA-256
`7373256a63499984e9774d436613df6ee0323a57250ebd5994dc5f3d80d1a34d`).
Of its 67 matched comparisons keep the 43 with all 24 raw times populated
across D and E. To limit downloads take one 384 file per date with the most
complete comparisons (earliest stamp breaks ties), requiring six comparisons
so one cannot shift a date rate by more than 1/6. Inventory seen,
along with previous scores and case studies, no new waveform outcomes.
These are the only three files. Verify [FLAC hashes](../ble-missing-middle/echo.sha256)
before reading. Stop on mismatch. Use no other dates or raw channels.

| 384 stamp (UTC file name) | paired 705 view | matched comparisons |
| --- | --- | ---: |
| 20191101T204618Z | 20191101T203956Z | 8 |
| 20191102T094618Z | 20191102T093956Z | 8 |
| 20191105T180618Z | 20191105T175958Z | 6 |

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
by University of New Hampshire and JASCO Applied Sciences through NOAA
NCEI, 2020. All views including 705, [T-2986](../../tools/whale-minutes.md)
and [T-3326](../ble-missing-middle/echo-plan.md#build-the-references)
are one spent group per date. No fitting across examples, reservation or
blind split. D used two linked trains separated by at least 20 degrees on
each instrument. E used a possible later surface return within six degrees
of the bearing and five degrees of predicted elevation. They were matched
on lag at 384 within 10%. These proxy labels and centre selection already
use array information. Only the new central prediction withholds channel 4.
[Known faults](../../tools/known-faults.md) include lean, uncertain station
separation and depths, local headings, range errors and uncertain species.
Make no new geometric, species or propagation inference. A label can be
wrong. This is a retrospective instrument test using later flanks. There
is no identified caller or listener, animal clock, next-action horizon or
test of a missing response. No progress check is at stake.

## Freeze the prediction

1. At 384 alone use zero-based samples raw_a_0,1,2 and raw_b_0,1,2
   (earlier, centre, later) on the same 16 kHz clock, no offsets,
   resampling or filtering. Read float64 [−64,64) around each, channels
   1 through 4. Abstain on a row if any cut is incomplete, reaches
   absolute 0.999, overlaps another of its six cuts or has zero spectral
   energy on channels 1–3. Subtract no mean. Use symmetric Hann
   (numpy.hanning), 128-point real FFT along time, bins 16–60 inclusive
   (2–7.5 kHz). Treat positions as supplied by the
   [guided channel 3 search](../ble-missing-middle/echo-plan.md#replay-the-unaltered-field-recordings).
2. For each train and frequency, normalize each of the two flank vectors
   by its four-channel Euclidean norm (leave zero as zero). Sum their
   outer products with their conjugates. Use its top unit eigenvector
   as a local response across the four channels. Unlike the
   [parent estimate](../ble-missing-middle/cancel-plan.md#four-channel-rule)
   there is no smoothing or direction input. Drop bins with a top
   eigengap ≤1e−10 in either response. No central information here.
3. For each remaining bin form the two columns from channels 1–3 of
   these responses. Require smaller/larger singular value ≥0.25
   (zero maximum fails). Use identical bins for all models. Below
   12 bins (1.5 kHz) abstain. Adapt the
   [parent error rule](../ble-missing-middle/mixture-plan.md#predict-each-of-four-held-out-channels)
   to a single withheld sensor. Given the centre sum on channels
   1–3, fit A only, B only and A+B by complex least squares per bin.
   Multiply those coefficients by the corresponding flank responses
   on channel 4. Only then compare to the actual sum on 4.
4. Sum squared complex errors across retained bins for each model.
   Count B recovered given A when EAB < 0.8 EA and EAB ≤ 0.25 P.
   For A given B substitute EB for EA. P is actual channel 4 energy
   on retained bins, require P > 0. Count a pair only when both pass.
   Record both directions, failures and abstentions. All abstentions
   stay in the denominator as non-detections.
5. Primary sum aligns both centres at zero, scaling each cut to unit
   spectral norm across channels 1–3 and all 45 bins before addition.
   Repeat unscaled to expose attenuation. For each row test A alone,
   B alone and each alone plus its own half-strength copy delayed
   48 samples (3 ms, zero-fill the first 48, truncate at 128 before
   windowing). These are one-input controls, not guaranteed single
   animals. E adds a different possible path. Test template specificity
   by swapping entries 1 and 4 of B's flank responses, redoing the
   conditioning and balanced sum test. No search over replacements.

## Decision and replay

Predict D passes more often than E even after balancing, with ≥50% D,
≤10% E, ≤10% in each one-input condition pooled over labels and ≥20
points lead over swapped D. Average fractions equally over dates.
Require D > E after dropping any date and at least four non-abstaining
rows per label per date on the primary test. Insufficient support is
inconclusive. Otherwise a single failed requirement retires this rule
for separating these references. These are engineering targets, no
population interval. Show paired discordances, each date and deletion
range. Repeat descriptively dropping later comparisons sharing any
384 cut (overlapping sample ranges in either label, scan by pair number,
also drop internally overlapping comparisons). Compare with independent
SVD response estimation and direct normal equations on every decision.
Run `python3 -I experiments/ble-folded-returns/check.py DATA` with
NumPy 2.3.5 and SoundFile 0.14.0. No new animal observations.
