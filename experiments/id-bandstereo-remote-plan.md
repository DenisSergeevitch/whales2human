# Do different clicks match across the two channels of CETI22-027?

Exploratory @alitsvin study with Codex, separate from [typed matching](id-bandstereo-plan.md).
This 9 July 2022 recording has known whole-file channel correlation
0.96115, 91 marked rows, five 10-second episodes and no type column.
[Hidden openings](../theories/failed/hidden-opening-pairs.md) repeated
overlap recovery on channel two. [Echo shape](../theories/failed/echo-shape.md)
and [peak timing](../theories/current/remote-peaks.md) also examined
both channels. Here retrieve the paired series across channels using
different clicks, with continuous interval controls. Persistent conditions,
gain differences or shared circuitry could explain agreement. The task
ends after both series, without speaker, listener or behavioral inference.

Use only [S62R](../SOURCES.md#s62r-remote-codas) CETI22-027 WAV and XLS
with [manifest](paired-opening.sha256) hashes. Convert all nonempty
first-sheet times to nearest 96 kHz sample. Group sorted rows by gaps
over ten seconds from running latest end. Require ≥4 clicks and successive
gaps ≥50 ms, ensuring separated pulse and earlier cuts. Locate peaks
separately per channel by the [paired-opening](paired-opening-plan.md)
idea. In a ±40 ms neighborhood per mark apply fourth-order Butterworth
3–20 kHz bandpass with scipy sosfiltfilt. Maximize RMS of [t−12,t+12)
within ±192 samples of mark, earliest tie. Require each peak ≥4 times
median RMS over ±2880 samples and channel centers ≤96 samples apart.
Use raw PCM for scores. For each center and its −2880 sample control
take [center−192,center+768) for level and [center−96,center+96)
for spectrum. Exclude entire rows on any missing or clipped (−32768,
32767), zero band energy or zero demeaned RMS cut. Reject if a center
or early center lies less than 1152 samples from any other mark in
any row. Check disjoint cuts explicitly, including both channels.
As calibration diagnostics report native clipping, absolute zero-lag
correlations, RMS gain and peak time differences on the channels,
including pulse and control windows at common annotated positions.
A median absolute pulse correlation ≥0.9999 makes the test a near-copy
diagnostic only. No in situ hydrophone calibration assumed.

Pair within episode at equal count and duration ratio ≤1.10. Require
maximum absolute difference of corresponding interval shares (each
gap divided by full row duration) ≤0.02, a two percentage point
coordinate tolerance. Use exact integer comparisons. Require disjoint
whole row spans [first−50 ms,last+20 ms). For the primary nonoverlap
subset take pairs greedily by smallest share difference, then duration
ratio, then ascending worksheet pair, skipping any span overlapping
a retained span. Report all candidates too. Freeze support before scores.
Stop if empty. One episode permits descriptive results only.

Use [bandstereo](id-bandstereo-plan.md) odd vs even and reverse, both
query series and channels, opposite channel and parity for both targets.
At native 96 kHz use a 192-point Hann taper and real FFT, squared modulus
summed in six 3 kHz bands from 2 through 20 kHz (left inclusive, final
edge included), divide by total, add 1e-12 and log naturally. Compare
coordinate medians by Euclidean distance. Compare mean click level
(20 log10 demeaned RMS) by absolute difference. Repeat both 30 ms earlier.
Closer wins, exact ties half. Average eight directions per pair, pairs per
episode then episodes equally. Show omissions and both channel directions.
Require pulse spectrum above half and earlier spectrum overall and under
each omission in both panels. Test added value over pulse level separately
under the same rule. No fitting. One file cannot establish transfer.

Pre-score calibration amendment. A concurrent metadata audit found
iXML track names MixL and Track 1. Treat the planned 0.9999 check as
a near-copy flag only. Stop at support if the tracks show strong
dependence (median absolute same-mark pulse correlation ≥0.95,
equivalent to ≥90.25% explained under a linear fit, or the independent
audit establishes a common feed). No evidence that a recorder mix is
a separate hydrophone. No retrieval scores have been computed.
