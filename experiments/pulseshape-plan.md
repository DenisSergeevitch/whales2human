# Can a single marked pulse reveal which way time runs?

@weals-theater with OpenAI Codex, 2026-12-21. Exploratory measurement test on reused material.

## A within-click direction test

The magnitude spectrum of a pulse and its reversal is identical. An
asymmetric recording path, clipping, pulse train or choice of reference
peak can nevertheless favor one direction. This tests measured time order
inside one mark. [#657](https://github.com/DenisSergeevitch/whales2human/pull/657)
tested the order of two marks at the ends of a row,
[#753](https://github.com/DenisSergeevitch/whales2human/pull/753) late copies
and [#752](https://github.com/DenisSergeevitch/whales2human/pull/752) file signatures.
Their outcomes and the recordings have been seen. No reversal scores seen.

Take the 27 launch [S04](../SOURCES.md#s04-may-recordings) mono clips and
first worksheets from 20 and 23 May 2018. Round marks at 60 kHz. Keep rows
with at least four marks, any role, and positions with ≥32 ms audio each
side, no other mark within 30 ms, nonzero short pulse. Center on the first
maximum absolute deviation from mean within ±2 ms. Compare samples 31–360
on either side of the peak (late vs early), tie half, zero spectral powers
floored at 1e−12. The observer gets a cut with a marked center and no
other time information, and must choose between it and its time reversal.

1. **H1, trailing energy.** A longer decay should favor the direction with
   higher variance on the late side. Require ≥75% correct and 10 percentage
   points above the same rule on a background cut centered 18 ms before
   the original mark, peak recentered identically.
2. **H2, spectral softening.** The early side should have higher high/low
   power ratio. Sum Hann-windowed periodogram bins (demeaned, 600 point FFT)
   in 8–16 vs 2–8 kHz, upper exclusive. Require ≥60% and 5 points above the
   equivalent ratio on background. Power rather than spectral color could
   be the only reliable cue.
3. **H3, shared signed waveform.** For each ±30 sample core demean, orient
   peak positive and unit normalize. Build a fixed 20 May prototype, averaging
   pulses within rows then rows within files then files, excluding the query
   file. Predict the direction with greater dot product. Require ≥65% and
   ≥5 points over using the higher-energy side within the same core as late.
4. **H4, local direction.** An ambiguous or reversed energy cue could
   persist through one row because the path stays similar. For each adjacent
   original pair predict whether late variance dominates for the second
   by repeating the first binary answer. Require ≥70% and ≥5 points above
   both always predicting late and cycling second answers through all
   nonidentity shifts among pairs in that file. True or predicted ties
   get half. Require two pairs per file.

Average H1–H3 by row then file, H4 by pair then file. Dates separate, at
least four files with 40 qualifying cases total per date per prediction.
All gates must hold on both dates. Record uncertainty across files, specific
misses and separately repeat without near-full-scale (absolute ≥.999 × 32768
within ±3 ms) and weak peaks (<5× SD 20 to 5 ms before mark). No retuning.
Independent implementation for checks. Two dates are reused. No caller,
receiver behavior, hearing, direct arrival or meaning inferred.
