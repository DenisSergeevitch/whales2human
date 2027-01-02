# Do blind click picks recover both edges of a marked sequence?

@eugeneasib with OpenAI Codex · 24 December 2026 · Exploratory, reused observations.

[T03](../../theories/current/endings.md) asks for independent boundaries. We reuse a published, count-stratified subset of S07, potentially shared with #619 and other WhAM analyses. Known before scoring: provenance, format, selection for echo inspection, and how the automatic Raven intervals are drawn. No annotation times were consulted to design the blind picker below. The control asks whether the actual times add information beyond the length of the crop.

Use all 20 WAV and corresponding *_selections.txt files in Teagan Smith's [Raven folder](https://github.com/teaganksmith/sperm-whale-codas/tree/eea375246e03cf7600a56a844d79ef5371f15281/raven_annotation/wavs), commit eea375246e03cf7600a56a844d79ef5371f15281. SHA-256 of the C-locale sha256sum *.wav *_selections.txt listing is 8b603dbe7e3c7debd6acd6f8a047ba6da3f2b6a35df81c95e58bd1e2d7a18b04. One reused pool, dates unresolved. Treat every cut as one proposed group. Decode with scipy.io.wavfile and save the first and last predicted peak in seconds for all clips before reading any selection times. Fewer than two picks abstain and count as misses. Score both extrema within 5 ms inclusive of min and max of End Time (s) minus 0.010 s (the exporter pads each peak). Also report first and last alone and 2 and 10 ms joint sensitivity. Compare to reflected boundaries [clip duration minus last, duration minus first], preserving crop and span. Summarize by sample rate and leave out each rate. Require at least 16/20 joint agreements and at least four more than the reflected control at 5 ms for reliable algorithmic agreement. This cannot validate biological endings outside the crops or replace an independent human observer.

Frozen waveform-only picker prepared by a separate analyst agent with no clip or label access:

```python
import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, sosfiltfilt


def detect(rate, audio):
    """Return click candidates in seconds, using only the whole waveform.

    Abstain below 32 samples. Subtract each channel's mean and apply a
    zero-phase Butterworth bandpass (order parameter 3, forward and backward)
    from min(1800 Hz, 0.12 * rate) to min(16000 Hz, 0.44 * rate).
    Average squared amplitude over channels and smooth with a centered
    0.5 ms box. Keep local maxima at least 12 dB above median power and
    within 28 dB of the strongest power. Require 18 ms between peaks,
    favoring taller peaks to suppress repeated pulses within a click.
    Round both windows to the nearest sample, with a one-sample minimum.
    The first and last retained peaks bound one candidate group per clip.
    Peaks mark energy centers, not verified direct arrivals or callers.
    """
    if len(audio) < 32:
        return []
    x = np.asarray(audio, dtype=float).reshape(len(audio), -1)
    band = [min(1800, 0.12 * rate), min(16000, 0.44 * rate)]
    sos = butter(3, band, btype="bandpass", fs=rate, output="sos")
    y = sosfiltfilt(sos, x - x.mean(axis=0), axis=0)
    power = uniform_filter1d((y * y).mean(axis=1), max(1, round(rate * 0.0005)))
    threshold = max(np.median(power) * 10**1.2, power.max() * 10**-2.8)
    peaks, _ = find_peaks(power, height=threshold, distance=max(1, round(rate * 0.018)))
    return (peaks / rate).tolist()

```

This is a measurement audit at the Hear stage. No recipient, action, causal ordering or forecast horizon is assigned. No new encounter is reserved. A positive result alone cannot advance the progress bar.
