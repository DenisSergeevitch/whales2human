# Which spectral predictions survive a move to separate raw recordings?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[The screen](https://github.com/weals-theater/whales2human/tree/a988785afe4110f6d16e88f85cb93c4028e639f5/experiments/interval-atlas/signals)
on [S182C](../SOURCES.md#s182c-click-spectra) and
[S19A](../SOURCES.md#s19a-retagged-deployment) selected three
forecasts. For 970 openings, reconstructing a band from the previous
spectrum gave absolute error 14,218 vs 36,834 and 16,977 in archive
units. In 967 openings, adding a peak ratio gave Brier loss .021707
vs .022434 for a large peak jump. In 961, a rise indicator gave
.153189 vs .154917 for a fourth-click maximum. We know the raw data
coverage and prior findings of [#803](https://github.com/DenisSergeevitch/whales2human/pull/803)
and [#796](https://github.com/DenisSergeevitch/whales2human/pull/796).
These new comparisons have not been scored.

## Separate raw dates, same three questions

Use [S04](../SOURCES.md#s04-may-recordings), 20 and 23 May 2018.
Reuse the [T-803 disjoint selection](https://github.com/weals-theater/whales2human/blob/e2f3a0c9936ccbb42e8e430cd8ca8da1d2c5d689/experiments/spectral-rank-plan.md)
for three marks or four as required. Use sw140a and sw143a only.
Use 240 samples at each mark, 256-point Fourier magnitudes from 2
through 16 kHz. Score each date separately. The archive used wearer
calls. Include both local roles here and also report wearers alone.
These are conditional measurements. No caller identity, recipient
or behavior can be inferred. Common propagation and clipping could
generate apparent continuity.

1. **Band repair.** After the third mark with 7–9 kHz hidden, estimate
   its missing sum by copying that band from mark two, scaled by
   the ratio of third to second sums in the visible part of 6–10 kHz.
   Compare absolute error to linear interpolation across the edges,
   scaling by all visible bins, and the same flank scaling from mark
   one. Abstain on zero denominators.
2. **Peak fork.** At mark two predict whether the third peak moves by
   at least 2 kHz. Add the ratio of second largest to largest strict
   interior local maximum of mark two to the two peak frequencies,
   two magnitude-weighted frequency standard deviations and log first
   time gap. Use first argmax over all bins for the dominant frequency.
   Abstain with fewer than two local maxima.
3. **Gain ceiling.** At mark three predict whether the next total
   exceeds all three. Add an indicator of two strict rises to log
   totals and the first two time gaps in seconds. Also compare to
   adding only the most recent rise.

Train each binary model on the other date by ridge regression with
training population standardization (scale one for constants),
penalty 10 on slopes, free intercept and clipped probabilities.
Use Brier loss. Report a half-turn rotation of the added cue in
test order (file, finish, row, floor of half length).

Require ≥20 observations per date, and ≥5 of each class per date
for binary tests. On sufficient support, retire each prediction
separately unless it beats every named comparison including the
rotation on both dates and its binary cue coefficient is positive
in both training fits. Keep as candidate only with ≥1% lower loss
against each non-rotated baseline each day and positive advantages
over those baselines after each evaluation file deletion and after
excluding rows peaking at ≥.999 full scale (fits held fixed).
Otherwise leave open. Show counterexamples, independently check
primary scores and preserve all three decisions. Two dates cannot
establish a population effect.
