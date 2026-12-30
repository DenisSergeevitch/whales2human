# Does phase loss suffice, and do the same receivers recover other tags?

29 December 2026 UTC, exploratory, after the time-domain test failed.
The held waveforms, delays and prior tests are known. Prior [#202](https://github.com/DenisSergeevitch/whales2human/pull/202)
found cross-tag spectral similarity unreliable on this same day.
[#3991](https://github.com/DenisSergeevitch/whales2human/pull/3991)
tested real field correspondence between separate stations on a
different archive. Change the question to spectrum with no phase and
no test lag selection. Include real same-arrival comparisons between
the two recorders as context, not ground truth or substitutions for
the failed primary.

Keep the primary [centers and training split](plan.md), 2–4 fit and
5–7 score, no first pulse. On 181 samples centered at each independently
chosen location remove mean, Hann taper, 600-point real FFT at 60 kHz.
Sum squared moduli in 18 bands of 1 kHz each covering [2,20) kHz. Take
10 log10 of positive powers and subtract each pulse's mean dB. Report
weak-band sensitivity by also using only [2,10) kHz. To absorb a stable
frequency response, predict each late shape from the early shape plus
the training mean of late-minus-early per band. Compare with the
training mean late shape and with the raw early shape. Score negative
RMS dB difference, high is good. Keep the primary gate and exhaustive
order and donor comparisons. The same training correction would
result from any permutation of the training correspondences.

In addition to both within-recorder early→late comparisons, fit early
on a→early on b and its reverse, likewise late→late in both directions.
For these pairs also use the main FIR method with exactly the same
split and independently selected time centers. Give all scores, never
infer replication. The new spectral claim needs every held donor to
win against alternatives plus the mean-score and ordering gates on
both recorders at the primary bandwidth. To check sensitivity, give
the spectral gate on the planted original-level positives, rotations
and repeated-donor controls, with regenerated timing picks. Same
12-of-24 minimum joint wins and ≤2/24 joint false alarms as before.
Do not promote a failed gate on another bandwidth.
