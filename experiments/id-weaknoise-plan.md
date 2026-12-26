# Does local signal strength suffice to prioritize the same timing calls?

Post hoc test on the 244 and 78 pooled calls in [weakrecover](id-weakrecover.md)
and [weakmask](id-weakmask.md). Winner correlation retained 120/120 and
38/38 hits. The second panel already tied timing. [Peakquality](id-peakquality-plan.md)
classified local detections. [Lagtag](id-lagtag-gate.md) compared a query
with earlier seed levels. #2324 matched B levels in shifted windows for
missing events. Here hold each issued lag and timing refusal fixed, and
rank by the strength of the two simultaneous signals without their relative
phase or correlation-maximizing shift.

Use the same channel 2 filtering, 100 ms excerpts and frozen centers.
Measure peak absolute amplitude on A in [−2,+8) ms and B in [−12,+18)
ms, exactly the samples available to the waveform statistic. Estimate
local background RMS from [−40,−20) and [+20,+40) ms combined in each
excerpt. This leaves a gap to the target and to the filter edge. Define
SNR proxy as peak divided by RMS (zero for zero RMS and flag any).
Rank by A and B peaks, their SNR proxies and the smaller SNR. Larger
first, retain floor(half) timing calls per file, break ties by earlier
sample. No threshold fitting. Compare with the saved winner ranks at
the same budget, and independently recompute winner scores.

Separate panels, dates, files and omissions. Report hits, errors on
represented and outside trials, initial refusals, overlap and swapped
hits. Require more hits and fewer outsider errors than each SNR rank
after every omission and overall for a distinct advantage on a panel.
A tie at the ceiling cannot separate the mechanisms. Local background
can contain other events. This descriptive comparison does not isolate
phase from SNR causally or identify animals.
