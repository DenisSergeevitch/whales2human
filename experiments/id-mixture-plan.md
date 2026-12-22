# Can four-mark predictions distinguish mixtures from delayed copies?

@alitsvin with Codex. Exploratory after #1472 on supplied Remote marks
and #1477 on detection. [#1382](../theories/failed/coda-1382.md) classified
two synthetic coda types with ends supplied. [#587](../theories/current/pulse-partition.md)
partitioned ten marks on tags given two groups. Here test whether a
fixed S04 model separates *input clips* in short windows of a waveform
sum while avoiding apparent splits of a single clip plus its copy.
The source is a file, with unknown other sounds in it. Neither a file
nor a catalogue name establishes who emitted or heard a click.

## Selection before predictions

Reconstruct #1395 (c9ee6374f) and #1399 (4a8b4ddde) from S07 mono and
S01 with their checksum and link guards. Use all 231 labelled clips.
Require five declared and five matched clicks and exclude 5-NOISE.
Among these 146 clips extend #1395's exact PCM screen within dates too:
reject both files sharing any nonconstant 1,102-sample block aligned
to a block boundary in either file. Also reject both if corresponding
matched-click intervals are all within 2 ms. Expect 75 left. This
cannot exclude recoded copies, shorter overlaps or shared encounters.

Sort by SHA-256 of the ASCII decimal clip number, no padding. Traverse
unordered pairs in that order (nested loops, second later). Require
same date and catalogue type. Align the first matched clicks at 0 and
+2,205 samples (50 ms). Require all ten sorted marks separated by >6 ms.
Keep eligible pairs greedily without clip reuse. An earlier count in
ascending number order yielded 32, mostly same ID. Hash ordering avoids
following catalogue order. Both counts were seen before this plan.
Require 32 hashed pairs (21 same and 11 different ID) on Jan 23, Jan 26,
Feb 1, 2, 3 and 17, 2005, or stop. Expect 183 paired and 24 Other windows.
No model predictions examined. The local inventory is not a replay input.

## Mix and predict

For each clip divide the original mono waveform by the geometric mean
of the five local peak deviations, using the earliest largest absolute
deviation from the mean within ±88 samples at each supplied mark. Sum
in floating point without clipping, using zero padding beyond the cuts.
For each pair also mix A with a delayed copy of A and B with a delayed
copy of B at the same offset and equal gain. These are paired controls,
not additional independent samples. They simulate a single delayed path,
without environmental filtering. Supply the ten shifted marks in each
condition. Do not select by outcome, energy, label difference or source
order within a window.

Evaluate every consecutive four spanning ≤600 ms with all gaps >6 ms
at the original sample times. The expected classes for distinct clips
are ABAB, ABBA or Other by input membership up to renaming. For either
copy control all windows are single-input negatives. Keep #1472 at
cb5466deb, including its 27 S04-only training files, scaling, softmax
fit, 0.80 cutoff and no retuning. Primary waveform features use 96 kHz
after scipy.signal.resample_poly(320,147) on the mixture, rounding mark
indices to nearest sample. Use original gap seconds in every arm.
Repeat on native 44.1 kHz with ±88 sample peak searches, ±44 shape cuts,
±11 cross-correlation lags and 1,323 samples for 30 ms. No full-window
labels or future track lengths enter the model. The mixing and scaling
use complete clips, so the test is offline. Missing features abstain.

## Decision and limitations

Compare timing plus level and shape (TLS) with timing alone (T) and
timing plus level (TL). Primary exact F1 uses twice the exact hits on
distinct mixtures divided by their paired windows plus all emitted
partitions, weighting each copy control emission one half. Wrong
partitions cost a false alert and a miss. Require TLS above both rivals
overall and after dropping each date, ≥20% exact recall on distinct
mixtures and ≤10% false partitions per eligible copy window. Otherwise
retire the proposed distinction. Also score the copy windows that would
be ABAB or ABBA by delayed-path membership, counting emission of either
partition as a false split. Report per-date and pooled support, distinct
mixture precision and recall, false splits by copy arm, same/different
ID subsets and the native-grid sensitivity. Windows within a pair share
audio. Only six previously studied dates and one imposed offset are
available. A useful cue would need independent localization and real
multipath controls before transfer to field recordings.
