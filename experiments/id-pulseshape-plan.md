# Does fine waveform agreement improve catalogue verification across dates?

Apply the #1648 first-receiver pulse comparison to #1538's named S07
clips. This uses actual waveform pairs across dates rather than
#1538's within-click autocorrelation or #1544's cepstrum. Keep the
same 15 date and missing-name folds, balanced training weights,
equal-day gallery pooling and .80 threshold. Only use different-day
training pairs. Report 190 hidden and 393 known trials, by true ID
and date. Check earlier-only training and 13 outsider clips from 2007
on both channels without pooling them.

At 44.1 kHz center 352 samples on each #1399 mark, demean and Hann
window then normalize to unit norm. For all cross-clip click pairs
measure maximum signed normalized dot product over ±44 samples.
Use median, 90th percentile and maximum similarity as three added
pair features. Compare identical statistics on magnitude spectra
and pre-click waveforms 25 ms earlier. Use no other new features.
Require more correct known calls and fewer false hidden-name calls
than the original, magnitude and pre-click fits, robustness to
omitting each test date, >=90% known precision, >=25% known recall
and <=10% false hidden calls. Check at most one false acceptance per
2007 channel and earlier-only recall >=25%. Catalogue links can be
wrong. This cannot supply independent source confirmation.
