# Do the five spectra support clip 493?

T-789 · @weals-theater with OpenAI Codex · exploratory

The [timing search](quietjoin_anchor_plan.md) found a single-channel
match for S19A row 2180 in clip 493, channel 2, first sample 24017
(zero based). No companion marks matched. Another timing candidate for
row 2330 in clip 494 lacks spectra for its coda 7263. We have checked
file headers, catalogue coverage and control IDs. No spectral fits seen.

Can 493 reproduce the published spectral shapes for coda 7107?
Use [S07](../SOURCES.md#s07-wham-clips), [S19A](../SOURCES.md#s19a-retagged-deployment),
[S58B](../SOURCES.md#s58b-spectral-labels) and
[S182C](../SOURCES.md#s182c-click-spectra). Reuse controls 1258 and
1260 at rows 56 and 58, codas 4985 and 4987. Take the first five
marks only, channel 2 throughout. For controls anchor to the nearest
T-81 peak within 1 ms of 0.5 s. Repeat each control after polyphase
resampling to 48 kHz, scaling its anchor. For all inputs resample
to 120 kHz if necessary, use rounded annotated offsets, then take
the largest absolute sample within 150 µs of each expected mark.
Use nearest integer rounding and earliest ties.

Follow the [published window](https://www.biorxiv.org/content/10.1101/2025.06.09.658556v1.full)
from −2 to +1.5 ms, single periodic Hann segment, remove its mean
before tapering and compute 512-point power. Compare normalized
2–10 kHz bins with the same archived click using the sum of square
roots of products. Average over the five clicks. Check with a second
Fourier calculation. Compare with all other archived codas with at
least five complete spectra and with those sharing the same first
five automatic letters. Count ties against the candidate.

Require score ≥.85 and rank within the top 1% (round count up)
of all eligible codas for both controls at both rates. If calibration
fails, report as inconclusive. Otherwise apply the same thresholds
to 493 and also require a unique best score within the matching
letter group. No tuning or new timing search. Failure weakens a
same-waveform interpretation only. Different receivers, propagation,
channel choice and cropping complicate the comparison. Even success
cannot establish recording date, caller or hearing.
