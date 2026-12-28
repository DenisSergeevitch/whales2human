# Can cutting a window make an eight-pulse train look short?

@eugeneasib with OpenAI Codex · exploratory HEAR audit · 27 December 2026

[#2483](https://github.com/DenisSergeevitch/whales2human/pull/2483)
found gaps between Cabrera recorder files. [#3872](https://github.com/DenisSergeevitch/whales2human/pull/3872)
found most planted triple failures at peak detection on S06. Here the
same signal and noise occur in paired cuts. If losing two pulses leaves
a short detected run even when six remain, compare that result with
simply deleting the same two positions after detection. Previous results
seen. No natural train lengths, coda labels or file-boundary truth.

## Scope

Reuse all 24 [T-1543 single-file selections](../id-cabrera-data.md)
on six August 2024 dates from [Jankauskaite et al., S1543C](../../SOURCES.md#s1543c-cabrera-glider),
CC BY 4.0. Use `select` and `read` in [the loader](../id_cabrera_data.py)
at `201be8534aa2094f9a4818a552efc3858b634100` with the original table,
FLAC hashes, 240 kHz and mono checks. Both annotation classes supply
backgrounds containing unknown signals. Keep each full recording and
date together. No training or independent test.

The [ENS 85](https://challengedata.ens.fr/challenges/85) training WAVs
and labels require registration and are unavailable here. Its two
BAHAMAS entries lack dates and device identifiers on the public page.
They cannot establish duplicate sessions. Exclude CARI'MAM, including
the separate 72 Pm candidates and all reserved data. Any future use needs
a separate plan with verified training sessions and 200 ms noise windows.

## Paired placements

Resample each whole selection by SciPy resample_poly(2,5) defaults to
96 kHz. In separate copies place eight pulses 150 ms apart with train
midpoints at 2.14, 2.32, 2.50, 2.68 and 2.86 s. Use integer samples.
At offsets j = −48 through 48 use cos(2π·22000j/96000) exp(−0.5(j/8)²).
Add in floating point before cutting. Each cut is two seconds, half open.

* Middle puts the train midpoint at 1 s.
* Left puts pulse 3 at 60 ms, removing the first two. Right puts pulse
  6 at 1.94 s, removing the last two. Pulse numbers start at one.
* Intact edge controls put pulse 1 at 60 ms or pulse 8 at 1.94 s.

Use fourth-order Butterworth 15–35 kHz bandpass, sosfiltfilt, then
uniform_filter1d of squared samples, size 24. Let P be the median of the
four nonoverlapping half-second median powers of the untouched middle
cut. Scale each pulse to peak power 80P when alone at sample 2048 of
4096 zeros. Hold amplitude fixed across cuts. Repeat at 12P and zero
to measure weaker recovery and incidental matches.

Filter each cut independently. Divide power by linearly interpolated
half-second medians of that cut at 24000 + 48000i, constant tails.
Require positive medians. Use scipy.signal.find_peaks with height ≥20
and distance 960, then exclude peaks within <4800 samples of either
edge or <288 of an integer second. Mark a retained pulse hit within
±24 samples. For deletion alone take the middle hits on the same six
retained positions. Verify masks independently and check ideal hits.

## Decision

Call the longest consecutive run of hit positions short at 2–5, long
at 6–8, unusable at 0–1. Report all three over **all** trials and give
zero-insertion matches separately. Average sides, placements and clips
within date, then dates equally. At 80P require higher short fraction
on the two clipped edges averaged together than in the middle, overall
and after omitting each date. Otherwise unsupported. Report the paired
difference by date, deletion-only change, recutting minus deletion, and
intact edges versus middle. These overlapping cuts estimate the response
to imposed truncation on selected clips, without identifying a natural
pause, source, listener or independent replication.
