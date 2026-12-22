# Masked measurement A · stereo energy peaks

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The analyst knows the previous aggregate finding and selection counts.
The inherited conversation included a source locator. The operator
removes source names, absolute times, annotations, expected lags, pairings
and classes. No masked sound or per-window score was inspected before
this plan. Apply the same algorithm separately to all 26 anonymized
80 ms stereo 16-bit PCM windows at 120 kHz. The nominal target lies
within 5 ms of the centre. Either channel can have other arrivals.

## Before unmasking

1. On the whole file, apply a fourth-order Butterworth bandpass
   (SciPy SOS, forward and backward) and centred 13-sample RMS at
   3–30 kHz. Repeat at 2–20 kHz with 19 samples and 5–35 kHz
   with 9 samples. Work in PCM counts. For each channel and pass
   use median RMS over [2,20) and [60,78) ms pooled, floored at one
   count. The peripheral baseline can include signals.
2. Keep local maxima in [22,58) ms with height ≥6 times baseline
   and prominence ≥20% of their own height measured within ±.50 ms.
   Enforce ≥.70 ms separation per channel by descending height.
   Break ties by earlier time throughout. Take mutual nearest left
   and right peaks within .30 ms. Date each peak by the channel
   midpoint. For each channel estimate its front by walking back up
   to .35 ms while the envelope stays at or above the larger of 25%
   of its peak and three times baseline. Mark a front still above
   threshold at the limit as censored. Zero-phase filtering and
   smoothing make these operational times, not physical emission times.
3. Report every primary stereo peak, counts of unpaired channel peaks,
   and the range of channel front and peak times across the available
   passes. Stable means a reciprocal nearest stereo midpoint within
   .25 ms in each alternate pass. Keep unstable detections visible.
   Flag multiple primary stereo peaks in [35,45] ms, no peak there,
   and PCM rail hits anywhere in the window.
4. At each primary midpoint rounded to the nearest sample (half up),
   correlate a 49-sample filtered left segment with filtered right
   segments shifted by −12 to +12 samples. Demean and normalize by
   both norms. Choose maximum absolute correlation, retaining sign.
   Positive lag means the right channel is later. A zero norm gives
   zero correlation. The lag is unresolved for |r| < .65, a search
   boundary winner, or a rival at least three samples away within .05
   of the winning absolute correlation.
5. Consider all ordered triples of stable peaks with at least one
   midpoint in [35,45] ms. Both gaps must be 1.5–10 ms, differing
   by at most .10 ms. Require resolved lags with range ≤3 samples.
   A triple suggests the mean of the two spacings. Abstain if no
   triple qualifies, the spread of suggestions exceeds .10 ms or
   either channel clips. Otherwise report the median and range.
   These thresholds were set as a conservative diagnostic. Even
   agreement can arise from reverberation or independent arrivals.
   An abstention leaves a two-pulse click possible.

Run `python3 -I masked_rms.py MASKED OUTPUT`. Save peaks and window
decisions, including abstentions, before the operator reveals the key.
A second channel or pass checks robustness on the same recording.
This procedure cannot establish source identity or hearing.
