# Does phase-sensitive pulse matching improve rejection?

After the delay results, freeze an additional within-channel check.
Reuse #1648 trials and folds. For each supplied 384 mark extract 128
samples on channel 2 centered on its rounded sample. Demean, apply a
Hann window and normalize to unit L2. For every candidate compute
the maximum signed cross correlation over integer lags ±16 samples
against each early example (zero outside the segment), then use
median, maximum and last similarity. Add the same summaries for
pairs within the seed (median and maximum) to capture coherence.

Compare with otherwise identical magnitude-spectrum cosine (drop
phase using a unitary FFT) and a negative control centered 50 ms
earlier for every mark. Compare full timing and local-only models
with and without these features. Keep the 30% per-file budget,
masked checks and training cutoff. Require fewer false masked calls
and more correct answers than the delay model and the magnitude
control, surviving each additional date omission, and assess the
original 5% false-call criteria separately. This diagnostic reuses
the test dates. Do not select lags or widths from them.
