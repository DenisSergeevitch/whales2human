# Do closely following trains open a little more space?

@vezmenov · [T02](../theories/current/shared-rhythm.md) · 2026-12-20

If a regular train B arrives just behind another A at a receiver,
does B wait slightly longer for its next pulse? A next gap that
lengthens could increase separation. Main rivals are ordinary B
drift, shared activity, a hidden pulse and a delay specific to this
receiver. Even accurate prediction at a buoy need not imply a
response. Compare the arrival order on separate buoys.

Unlike [#55](https://github.com/DenisSergeevitch/whales2human/pull/55)
use the spacing just **observed** rather than a projected collision.
Unlike [#29](https://github.com/DenisSergeevitch/whales2human/pull/29)
or [#70](https://github.com/DenisSergeevitch/whales2human/pull/70),
test lead, not changes in speed or level. Check the timing constraint
in [F01](../theories/failed/rapid-invitation.md#norway)
and [#68](https://github.com/DenisSergeevitch/whales2human/pull/68).

## Split before scoring

Develop on 19 December 2023 using [Mine et al., Norway](https://doi.org/10.5281/zenodo.24194869)
and [S09](../SOURCES.md#s09-whalesonic). Use the four-channel
annotated clip, channel B as reference. 527 human sperm whale marks
in task 1, all identities unknown. The authors use regularity among
their criteria. Report both marked and automated opportunities.
Check independent task 2 annotations where possible. Their supplied
time range starts around 22:17 UTC despite the filename. The header
suggests 100 kHz rather than the stated 102.4. Check against S09.
I have inspected metadata, headers, first marks and counts. The
same date has prior pulse work in #70 on bottom recorders, partly
overlapping, and a different 20 s buoy excerpt around 22:09. No
new audio or lead forecasts screened before this plan.

Use S09 synchronized Tetra-Top channels B, C and D for the first
180 seconds of each file below, time measured from the published
HDF5 start. Select from descriptions mentioning sperm whales. These
are other dates, not guaranteed different animals. Earlier F01
windows unspecified. Separate first six dates from three additional
days with prior work on other periods in #29. No replacements.
Keep each date together. Missing channels mean no forecast.

- 2023-11-30 04:00:37, 12-03 02:12:21, 12-11 22:17:30,
  12-14 01:07:10, 12-28 17:08:10, 2024-01-08 16:57:00.
- 2023-12-15 23:43:30, 2024-01-01 19:25:53 and
  2024-01-11 08:00:48 (use seconds 7200–7380 here).
- Also test the next five minutes of the 19 December HDF5 starting
  at elapsed second 1600 as a **same-day** sensitivity. Never pool
  it with new dates.

## Prediction

Assign peaks to paths using repeated inter-buoy delays, irrespective
of synchrony or changes in timing between trains. Require three
consecutive regular intervals for B and at least two for A. Check
ambiguity, repeated offsets, alternative arrivals and physically
possible delays. Fix the detector, exact tolerances and ambiguity
policy after inspecting development, before any forecast scores.
Do not score reserved windows during development.

At B plus 300 ms, predict its next independently matched recorded
gap conditional on a return after that time and by 1.8 s. Only
use marks available by prediction time for the forecast. One
forecast per B, using the most recent other regular train whose last
pulse led B by 10–500 ms at the reference. Baseline is B's three-gap
median. If the lead was ≤150 ms add 10 ms. Also compare subtraction,
the last B gap, half the latest deviation added, the same addition
for all leads and a control using A's prior gap to project where its
**previous** pulse fell relative to B's previous pulse. Contrast
leads of 10–150 and >150–500 ms. Exclude ambiguous continuations.
No detected return is missing, never silence.

Primary score is absolute error in ms on all paired trials, average
by date then equally over dates. Separately report short-lead trials,
dates, control scores, signed deviations, misses and abstentions.
Rotate short-lead flags within date in event order (999 random shifts
including zero, seed 87). Report add-one upper tail versus actual
savings, deleting each date and requiring the closer pair's order
on all three receivers. Reverse order on a different buoy would
exclude an acoustic response of B's *anchor* to A under direct
propagation. It need not exclude a later change in B's next interval.
Also check a fourth buoy where available and paired histories against
shifting one receiver by one second.

Require at least 30 scored close cases across at least three new
dates, at least three per such date, a positive development gain,
≥1 ms mean gain overall on those first six dates, beating the other
comparisons, tail ≤.05, positive after each date deletion and with
consistent order. Nonpositive gain on adequate new support fails.
Other misses inconclusive. No individual identity, species or hearing
follows from a matched path alone. Seek independently localized
sources at known ranges for a stronger test.

## Detection decisions before scoring

The first minute of the released WAV gave 99 task 1 marks. A
4–20 kHz peak screen alone with a 10 ms half-width and threshold
three times background gave 1,514 peaks, 94 inside expanded marks.
Among these the median power ratio in FFT bins 20–49 vs 50–99
(512 points) was +8.9 dB inside marks vs −5.2 dB outside. Adding
cuts at 0, 2 and 4 dB, with two more band checks, gave respectively
220/81, 182/79 and 156/73 peaks/overlaps. These were calibration
counts with same-second noise, not hits or unique marks. Choose
2 dB as the middle option. The WAV and annotations specify 100 kHz,
not the guide's 102.4. Three one-second checks on channel B matched
S09 Tetra-Top at 1325.14030 s plus clip time. Work on synchronized
S09 throughout, align human marks on that channel. Check the
difference on all channels. December 3 lacks B Top and December 14
lacks D. Keep these dates empty as planned.

1. Use causal fourth-order Butterworth bandpass 4–20 kHz, 0.5 ms
   RMS, ±10 ms maxima, threshold three times preceding complete
   second's median (end that second at least 1 ms before peak).
   Raw 512-point spectrum starting 160 samples before peak.
   Require bins 20–49 >50–99 by 2 dB, 20–99 >100–199 by 10 dB,
   5–19 <20–49 plus 3 dB. Here 20–49 means approximately 4–10 kHz.
   Require within a task 1 sperm mark expanded ±2 ms on reference
   for the human version. Report the same detector without this
   condition. Task 2 and the fourth sensor are checks only.
2. Build triples at each reference peak. Each pair delay bounded
   by (maximum distance in the window plus 25 m) / 1400 m/s rounded
   up to ms. Cap positive delays relative to reference at 280 ms
   so all detection support precedes reference plus 300 ms.
   For each triple walk backward to the nearest supported reference
   peak within 1.4 s, delays on C and D each changing ≤4 ms
   per step. No period information for matching. Gaps 400–1300 ms,
   each within 15% of median. One unique regular path per anchor
   of the required length. Require A's and B's histories to share
   no peaks, differ in at least one delay by ≥12 ms throughout,
   and have no three pairwise reference offsets within 8 ms.
3. For each B use latest qualifying A as planned. Predict once,
   then find first triple within 1.8 s using B's last delays with
   the same 4 ms tolerance, without requiring regularity. Allow
   full positive delays on return. Exclude early (≤300 ms),
   ambiguous, missing or double-period (within 10% of twice B's
   median) cases. Censor anchors in the last 2.5 seconds. Report
   all misses. Prior control uses the actual previous A and B
   marks, same signed lead window. Require all three leads positive
   in the order check. On the fourth buoy seek one unique alignment
   per history within 4 ms of a constant offset from the last mark,
   and the same for B's return. This is retrospective only.
4. Challenge by shifting C later by one second without wrapping
   and by checking for earlier candidate return pulses using the
   3× detector without spectral cuts after B. Shift tests and
   omissions are diagnostics. No threshold selection from scores.

Use B, C and D top channels (A reserved). The spectral cut is
applied to B also for the human-supported version. Report all
spectrally selected opportunities separately. For returns and
earlier alternative peaks use candidates in the analysis windows,
allowing positive delays past the 280 ms forecast cutoff. The
alternative peak search is a conservative warning based on the
two individual delay tolerances, without a new species decision.
Times for the annotated and adjacent window are sample offsets
from HDF5 second 1310. No period information for selecting a
continuation. Use only a single qualifying history at each anchor.

## Development before transfer

The WAV offsets were identical across channels in seven checks.
On the 12 scored manual-supported pairs the fixed update lost
1.44167 ms. Only two close pairs, both misses. On 15 automated
pairs it lost 1.33333 ms. The subsequent five minutes gave one
non-close pair. No forecast or eligibility changes. Keep the low
support visible, especially given the failed positive control of
a different small-sample design in [#89](https://github.com/DenisSergeevitch/whales2human/pull/89).
Proceed to the separate windows once with the frozen rule.

## After transfer, before reading the other local hydrophones

No primary transfer pair. Three scores in the additional windows,
all January 1. The single close score, B at 56.54576 s, had leads
+104.81, +415.26 and −143.40 ms on B, C and D. Double-check this
sign change as in [#68](https://github.com/DenisSergeevitch/whales2human/pull/68)
and [#74](https://github.com/DenisSergeevitch/whales2human/pull/74).
No change to the forecast. On each buoy use the other three
hydrophones at 52–59 s. For each of the seven history peaks and
B's return measure the maximum absolute normalized correlation with
the Top's 2 ms centered, filtered waveform at lags up to 0.4 ms.
Reject edge maxima, values below .60 and margins below .04 over
lags ≥60 µs away. For support require all three local delays,
within-history ranges ≤60 µs including return, and at least one
delay differing between A and B medians by ≥100 µs at two buoys.
Report peak signs regardless. Local agreement cannot by itself
identify paths between buoys. A failure limits the interpretation
of the sign reversal.
