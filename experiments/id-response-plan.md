# Does a change of passband change the catalogue prediction?

@alitsvin with Codex. Exploratory after [#1399](id-pulse.md) and
[#1430](id-refine.md). We know the scores, ties and date composition
on these clips. No filtered catalogue predictions seen. #1395 added
spectral bands as features. #1438 tested sampling grids on a fixed
band. Here perturb only the waveform presented to a frozen classifier
and count changed names on exactly the same held-out calls.

[Paired S04 views](sensor-bias.md) confound the receiver, propagation,
orientation and noise on one date. The correction depended on window
length. Do not treat their spectral ratios as device transfer functions.
Use fixed digital filters as sensitivity tests. No claim about the
response of any real hydrophone or about generalization to new hardware.

## Frozen comparison

Use the pinned #1395 and #1399 scripts as supplied in this tree and
their [S01](../SOURCES.md#s01-dominica-dialogues) and
[S07](../SOURCES.md#s07-wham-clips) hashes. Require 231 labelled clips,
the same 190 tests on Jan 23, Jan 26, Feb 3, Feb 7, Feb 17 and Feb 18
2005 and 142 original profile hits, or stop. Keep the same assigned
click anchors, intervals, labels and training clips. No redetection,
alignment search or new exclusions. Fit the original timing plus
2–5 ms profile logistic model and scaler only on other dates.

Primary perturbation: apply a 2–18 kHz bandpass to the whole held-out
44.1 kHz clip, recompute delay features at the frozen centers and
reuse the unchanged fit. The lower edge follows #1395's spectral
analysis and the upper edge #1438's nominal low-pass cutoff. Use
scipy.signal.firwin with 221 taps, Hann window, pass_zero=False,
scale=True, fs=44100. Center by np.convolve in same mode, float64,
no clipping or requantization. This offline symmetric operation isolates
spectral weighting from a bulk delay. Repeat with a narrower 2–10 kHz
stress band. Both bands are fixed before scoring.

Check unchanged replay and a polarity plus gain control (multiply by
−0.5). Require unchanged labels and profiles to numerical precision.
Separately refit scaling and classification with both training and
test waveforms filtered identically. This distinguishes mismatch from
the performance possible after adaptation. No selection between bands.

## Decision and diagnostic checks

For each date report changed names, correct-to-wrong, wrong-to-correct
and wrong-to-different-wrong counts, accuracy and gain relative to
the unmodified model. Average dates equally. Require at most 10% changed
names and no more than five percentage points of accuracy loss for the
primary band overall and after deleting each date score. Otherwise
retire the stability claim. Report pooled and per-label counts. Keep
the narrower band and matched refit descriptive.

As a simpler control repeat nearest training median of integer peak
lags with half-sample medians and fractional credit on exact ties.
Require 30 original ties and 142 fractional hits. Report changes of
the full nearest-label set, changes between unique choices, new and
resolved ties, and strongest peak shifts beyond 0.10 ms. Separate
these from profile flips. A changed assignment on a fixed clip does
not reveal which label is right. Catalogue labels incorporate acoustic
evidence. The next test requires independent source assignments and
paired, calibrated receiver measurements on new dates.
