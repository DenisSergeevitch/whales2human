# Can three earlier pulses help match a new one across stereo channels?

Local plan, 2026-12-21. Related to [T02](../theories/current/shared-rhythm.md),
[T-202](../theories/failed/sensor-shape.md), and [T-83 Q18](waveforms-report.md).
The [S07](../SOURCES.md#s07-wham-clips) release has no reliable per-file animal,
encounter or behavior labels. No recipient, response, forecast horizon or meaning
can be assigned here. Test a prerequisite for linking recordings. In a retrospective
two-choice test, can we recover which of two nearby pulse windows was recorded
at the same instant in the second channel, given only spectral shape?

**Prior access.** Read the reports, T-83 detector, release metadata and open PR
index. File transfers and checksum checks may precede this plan. No ABX scores or
listening-based selections seen. This is exploratory reuse of Dominica recordings.
One stereo file does not establish independent receivers or direct paths.

## Freeze before scoring

1. Use T-83's 1,501 pinned WAVs, overlap graph, minimum-ID representatives,
   excluding the group containing 1301. Skip mono and bit-identical channels.
   Use T-83's detector and resolved 9–17 kHz delays unchanged. Keep peaks with
   enough room on both channels for all windows below, centered on the detected
   frame and that frame plus its lag respectively. Require five, taking the first
   five only. No selection by level difference, rhythm, last click, or success.
2. Use 4 ms Hann windows (half-width rounded to nearest sample) of raw PCM.
   Sum squared FFT magnitudes in twelve consecutive 500 Hz bins from 2 to
   below 8 kHz, using a zero-padded 20 ms FFT
   for a 50 Hz frequency grid.
   Add 1 to each band sum in raw int16 units before natural logs. Subtract
   the mean of the 12 logs for shape. Log total band energy is the level control.
3. For each of peaks 4 and 5, X is a window on channel 2. A and B are windows
   4 and 5 on channel 1. Compare squared Euclidean distances, a tie scores half.
   Measure both queries, average within file. Neither timestamps, candidate order,
   length, nor the other X are features. Evaluate after both peaks are available.
   The raw comparison uses level-free shape. The proposed correction adds the
   mean (channel 1 minus channel 2) of shapes from peaks 1–3 to X only.
   Apply the same adjustment to level for a separate scalar competitor.
   Hypothesis: the channel difference is stable enough that correction improves
   discrimination. Rival: changing paths, mixtures or shared local noise dominate.
4. Negative controls: (a) center **all** windows 10 ms earlier and repeat the
   corrected comparison, including the offset estimate, (b) use the next eligible
   clip's shape offset in increasing ID order, wrapping within sampling rate,
   omitting a singleton rate from this control only. Repeat the main calculation
   with input channels swapped, redetecting peaks. Also report raw joint minimum
   total distance over the two permutations as a *different*, easier task
   using both X's. A shared additive adjustment cancels from its cost difference.
5. Primary gain is mean corrected accuracy minus raw, equally weighted by clip.
   Inconclusive with <100 eligible clips or <25 outside the largest rate in
   either direction. Otherwise require ≥5 percentage points gain and ≥65%
   corrected accuracy in each direction. For the original direction also require
   a positive gain after omitting each rate and each consecutive 100-ID block,
   and accuracy strictly above calibrated level and both controls on their
   eligible sets. Failing any requirement retires this specific prediction.
   Thresholds are practical choices. No model training, no biological holdout,
   no per-encounter p-value. Report exclusions, paired counts, rate breakdown,
   deletion ranges and all misses by file ID. Recompute from raw samples with a
   second implementation at fixed anchors. Show a gain, a loss and a miss when
   available. No parameter tuning on these outcomes.

Reproduce with Python, NumPy and SciPy, using the external S07 folder documented
[here](waveforms-report.md#reproduction-and-credit). Run
`python -I experiments/waveforms.py "$D" --groups > "$D/groups.csv"`, then
`python -I experiments/channel_abx.py "$D" --details > "$D/abx.txt"`.
The two-choice design adapts [ZeroSpeech](https://zerospeech.com/challenge_archive/2017/tasks/)
to event matching. The offset adapts [Westphal's channel normalization discussion](https://www.isca-archive.org/eurospeech_1997/westphal97_eurospeech.pdf).
Neither supplies whale labels.

## Timing diagnostic after the primary score

The corrected earlier windows already matched on 653/906 queries. Freeze a
descriptive check before inspecting other offsets. Keep every original and
reversed trial and its anchors. For each of the five peaks, move each channel's
window either 10 or 30 ms earlier than its own anchor, including recalibration.
Report both synchronous shifts and both different-shift combinations by rate.
Use the same 4 ms features. Do not remove nearby peaks from the control.
A fall with mismatched offsets suggests that simultaneous detail helps link
windows outside the target pulse. Nearby calls, echoes, recorder processing,
background and clipping remain possible. A control window is not certified
noise. This cannot rescue the failed primary hypothesis.
